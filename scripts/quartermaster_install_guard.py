#!/usr/bin/env python3
"""Process checks around a bundled Quartermaster package installation.

Never signals processes, contacts the radio socket, or changes service/radio state.
Installation holds the shared cap locks across APT and retains protected-state
receipts. Normal launch checks never run a package manager or change cap settings.
"""

import argparse
from contextlib import contextmanager, ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time
import types

HELPER = Path("/usr/lib/quartermaster/radiod.py")
UNIT = "quartermaster-radio.service"
LIMIT = 65536
# The helper accepts with a 1-second timeout and normally drains a 20-second
# scan plus a 3-second cancellation wait. Allow those bounds and a small margin.
WAIT_SECONDS = 30.0
STATE = Path("/var/lib/raspyjack/quartermaster-install/pending.json")
TRANSACTION = STATE.with_name("transaction.json")
HANDOFFS = {"cap_profile_client.py", "cap_handoff_owner.py", "cap_preference.py", "cap_runtime.py",
            "cap_profile_switch.py", "scout_gpio_setup.py", "scout_gpio_trial.py", "scout_companion_migrate.py",
            "update_client.py", "update_install.py"}



class Deferred(Exception):
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)


def limited(path, limit=LIMIT):
    with Path(path).open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Oversized inspection data")
    return raw


def app_running(proc=Path("/proc")):
    for entry in proc.iterdir():
        if not entry.name.isascii() or not entry.name.isdecimal():
            continue
        try:
            args = limited(entry / "cmdline").split(b"\0")
        except (FileNotFoundError, ProcessLookupError):
            continue
        if any(pair == (b"-m", b"quartermaster") for pair in zip(args, args[1:])):
            return True
        if any(Path(arg.decode(errors="replace")).name in HANDOFFS for arg in args if arg):
            return True
    return False


def ensure_app_closed():
    if app_running():
        raise Deferred(73, "Quartermaster or a hardware handoff is running. Stop + save, quit the app and wait for the handoff before retrying setup.")


def helper_digest(path=HELPER):
    try:
        raw = limited(path, 2 * 1024 * 1024)
    except FileNotFoundError:
        return None
    return hashlib.sha256(raw).hexdigest()


def process_identity(pid, proc=Path("/proc")):
    try:
        raw = limited(proc / str(pid) / "stat").decode("ascii")
    except (FileNotFoundError, ProcessLookupError):
        return None
    left, right = raw.find("("), raw.rfind(")")
    fields = raw[right + 1:].split()
    if left < 1 or right <= left or raw[:left].strip() != str(pid) or len(fields) < 20:
        raise ValueError("Invalid process identity")
    if fields[0] in ("Z", "X", "x"):
        return None
    ticks = fields[19]
    if not ticks.isascii() or not ticks.isdecimal() or len(ticks) > 20:
        raise ValueError("Invalid process start time")
    return {"pid": pid, "start_ticks": int(ticks)}


def helper_identity():
    if not Path("/run/systemd/system").is_dir():
        return None
    result = subprocess.run(["/usr/bin/systemctl", "show", "--property=MainPID", "--value", UNIT],
                            capture_output=True, text=True, timeout=3, check=False)
    value = result.stdout.strip()
    if result.returncode or not re.fullmatch(r"[0-9]{1,10}", value):
        raise ValueError("Helper process could not be inspected")
    pid = int(value)
    return process_identity(pid) if pid else None


def boot_identity():
    value = limited("/proc/sys/kernel/random/boot_id", 64).decode("ascii").strip()
    if re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", value) is None:
        raise ValueError("Invalid boot identity")
    return value


def uptime_ticks():
    value = limited("/proc/uptime", 128).decode("ascii").split()[0]
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) is None:
        raise ValueError("Invalid boot uptime")
    whole, dot, fraction = value.partition(".")
    scale = 10 ** len(fraction) if dot else 1
    units = int(whole) * scale + (int(fraction) if dot else 0)
    ticks = os.sysconf("SC_CLK_TCK")
    if type(ticks) is not int or ticks <= 0:
        raise ValueError("Invalid process clock rate")
    # /proc prints a finite precision, so include the entire next print unit.
    # Integer ceiling avoids floating-point rounding declaring a same-tick
    # helper newer than the file observation.
    return ((units + 1) * ticks + scale - 1) // scale


def snapshot():
    ensure_app_closed()
    digest = helper_digest()
    identity = helper_identity() if digest is not None else None
    ensure_app_closed()
    return {"schema": 1, "sha256": digest, "helper": identity}


def valid_snapshot(value):
    if (not isinstance(value, dict) or set(value) != {"schema", "sha256", "helper"}
            or type(value["schema"]) is not int or value["schema"] != 1):
        return False
    digest, identity = value["sha256"], value["helper"]
    if digest is not None and (not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None):
        return False
    return identity is None or (isinstance(identity, dict) and set(identity) == {"pid", "start_ticks"}
                                and type(identity["pid"]) is int and 0 < identity["pid"] < 2 ** 31
                                and type(identity["start_ticks"]) is int and 0 <= identity["start_ticks"] < 2 ** 64)


def wait_owners(owners, *, budget=WAIT_SECONDS, clock=time.monotonic, sleep=time.sleep):
    deadline = clock() + budget
    while any(process_identity(old["pid"]) == old for old in owners):
        ensure_app_closed()
        if clock() >= deadline:
            raise Deferred(75, "Update installed; radio-helper cleanup is still pending. "
                           "Close other radio clients and wait before opening Quartermaster. "
                           "An idle helper can take up to 60 seconds to exit. Do not stop a recording.")
        sleep(min(0.25, max(0.0, deadline - clock())))
    ensure_app_closed()


def valid_record(value):
    if (not isinstance(value, dict) or set(value) != {"schema", "boot", "phase", "previous", "installed", "owners"}
            or type(value["schema"]) is not int or value["schema"] != 1
            or value["phase"] not in ("installing", "waiting") or not valid_snapshot(value["previous"])
            or not isinstance(value["boot"], str)
            or re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", value["boot"]) is None
            or not isinstance(value["owners"], list) or len(value["owners"]) > 2):
        return False
    if value["phase"] == "installing":
        if value["installed"] is not None or value["owners"]:
            return False
    elif not isinstance(value["installed"], str) or re.fullmatch(r"[0-9a-f]{64}", value["installed"]) is None:
        return False
    return all(owner is not None and valid_snapshot({"schema": 1, "sha256": None, "helper": owner})
               for owner in value["owners"])


def secure_parents(path, *, create=False):
    for parent in reversed(path.parent.parents):
        if create:
            parent.mkdir(mode=0o755, exist_ok=True)
        info = parent.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
            raise ValueError("Unsafe installation-state parent")
    if create:
        path.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
    info = path.parent.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
        raise ValueError("Unsafe installation-state directory")


def read_record(path=STATE):
    try:
        secure_parents(path)
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022 or info.st_nlink != 1:
            raise ValueError("Unsafe installation-state receipt")
        raw = stream.read(4097)
    if len(raw) > 4096:
        raise ValueError("Oversized installation-state receipt")
    record = json.loads(raw)
    if not valid_record(record):
        raise ValueError("Invalid installation-state receipt")
    return record


def save_record(record, path=STATE):
    if os.geteuid() != 0 or not valid_record(record):
        raise ValueError("Administrative installation receipt required")
    secure_parents(path, create=True)
    fd, name = tempfile.mkstemp(prefix=".pending-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="ascii") as stream:
            os.fchmod(stream.fileno(), 0o644)
            json.dump(record, stream, separators=(",", ":"))
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        if temporary.exists():
            temporary.unlink()


def clear_record(record, path=STATE):
    if os.geteuid() == 0:
        if read_record(path) != record:
            raise ValueError("Installation state changed during inspection")
        path.unlink()


def check_pending(*, budget=0, clock=time.monotonic, sleep=time.sleep):
    record = read_record()
    if record is None:
        return
    ensure_app_closed()
    if record["phase"] != "waiting":
        raise Deferred(74, "Quartermaster setup was interrupted. Keep it closed and rerun the installer with --repair.")
    if helper_digest() != record["installed"]:
        raise Deferred(74, "The installed helper changed again. Keep Quartermaster closed and rerun setup with --repair.")
    if boot_identity() == record["boot"]:
        wait_owners(record["owners"], budget=budget, clock=clock, sleep=sleep)
    clear_record(record)


def begin(*, repair=False):
    ensure_app_closed()
    previous_record = read_record()
    if previous_record is not None:
        if repair:
            # A failed package transaction cannot be declared complete by PID exit.
            # Only an explicit reinstall may supersede it, after its possible owners leave.
            owners = []
            if boot_identity() == previous_record["boot"]:
                owners = previous_record["owners"] or [previous_record["previous"]["helper"]]
                owners = [owner for owner in owners if owner is not None]
                current = helper_identity()
                if current and current not in owners:
                    owners.append(current)
                wait_owners(owners)
            clear_record(previous_record)
        else:
            check_pending(budget=WAIT_SECONDS)
    previous = snapshot()
    record = {"schema": 1, "boot": boot_identity(), "phase": "installing", "previous": previous,
              "installed": None, "owners": []}
    save_record(record)
    return previous


def finish(previous):
    record = read_record()
    if (record is None or record["phase"] != "installing" or record["previous"] != previous
            or record["boot"] != boot_identity()):
        raise ValueError("Installation transaction does not match its receipt")
    ensure_app_closed()
    installed = helper_digest()
    if installed is None:
        raise ValueError("Installed helper file is missing")
    observed = uptime_ticks()
    owners = []
    if installed != previous["sha256"]:
        if previous["helper"]:
            owners.append(previous["helper"])
        current = helper_identity()
        # A start strictly after observing the installed file cannot be the old
        # process. Same-tick or earlier starts have uncertain loaded source.
        if current and current["start_ticks"] <= observed and current not in owners:
            owners.append(current)
        if helper_digest() != installed:
            raise ValueError("Helper changed during installation check")
    record.update(phase="waiting", installed=installed, owners=owners)
    save_record(record)
    check_pending(budget=WAIT_SECONDS)


def update_policy():
    """Load the reviewed policy bundled with the same source used by the builder."""
    source = Path(__file__).resolve().parents[1] / "vendor/quartermaster/packaging/update_install.py"
    policy = types.ModuleType("raspyjack_quartermaster_update_policy")
    policy.__file__ = str(source)
    # This administrative installer already executes this checkout's package
    # builder. Read source directly so stale bytecode cannot select another policy.
    exec(compile(limited(source, 256 << 10), str(source), "exec"), policy.__dict__)
    return policy


def protection(policy, root):
    return {key: list(value) if value is not None else None for key, value in policy.protected(root).items()}


def valid_transaction(value):
    if (type(value) is not dict or set(value) != {"schema", "phase", "platform", "version", "sha256", "before", "after"}
            or type(value["schema"]) is not int or value["schema"] != 1
            or value["phase"] not in ("installing", "verified") or value["platform"] not in ("pi", "cardputer")
            or type(value["version"]) is not str or not re.fullmatch(r"[0-9][A-Za-z0-9.+:~\-]{0,79}", value["version"])
            or type(value["sha256"]) is not str or not re.fullmatch(r"[0-9a-f]{64}", value["sha256"])):
        return False
    for state in (value["before"], value["after"]):
        if type(state) is not dict or not 1 <= len(state) <= 256:
            return False
        for name, identity in state.items():
            if type(name) is not str or not name.startswith("/") or len(name) > 4096 or ".." in Path(name).parts:
                return False
            if identity is not None and (type(identity) is not list or len(identity) != 4
                    or any(type(part) is not int or part < 0 for part in identity[:3])
                    or identity[2] > 0o7777 or type(identity[3]) is not str
                    or not re.fullmatch(r"[0-9a-f]{64}", identity[3])):
                return False
    return value["before"].keys() == value["after"].keys()


def read_transaction(path=TRANSACTION):
    try:
        secure_parents(path)
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022 or info.st_nlink != 1:
            raise ValueError("Unsafe protected-state receipt")
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("Oversized protected-state receipt")
    value = json.loads(raw, object_pairs_hook=unique_fields)
    if not valid_transaction(value):
        raise ValueError("Invalid protected-state receipt")
    return value


def unique_fields(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("Repeated receipt field")
        value[key] = item
    return value


def save_transaction(policy, value, path=TRANSACTION):
    if not valid_transaction(value) or len(policy.encoded(value)) > LIMIT:
        raise ValueError("Invalid protected-state transaction")
    secure_parents(path, create=True)
    policy.publish(path, value)


def check_transaction(*, repair=False, policy=None, root=Path("/")):
    record = read_transaction()
    if record is None:
        return
    if record["phase"] != "verified" and not repair:
        raise Deferred(74, "Quartermaster setup was interrupted. Keep it closed and rerun the installer with --repair.")
    policy = policy or update_policy()
    observed = protection(policy, root)
    # An interrupted first install can legitimately create the package's two
    # declared conffiles, but cannot silently accept a changed boot/user setting.
    for name, identity in observed.items():
        allowed = [record["after"].get(name)]
        if repair:
            allowed.append(record["before"].get(name))
        if identity not in allowed:
            raise Deferred(74, "Settings or boot state changed during setup. Keep Quartermaster closed and review the retained installation receipt.")
    if observed.keys() != record["after"].keys():
        raise Deferred(74, "Protected settings paths changed during setup; review the retained installation receipt.")
    if record["phase"] == "verified" and os.geteuid() == 0:
        if read_transaction() != record:
            raise ValueError("Protected-state receipt changed during inspection")
        TRANSACTION.unlink()
        policy.sync(TRANSACTION.parent)


def make_directory(policy, path, mode):
    if not os.path.lexists(path):
        policy.secure(path.parent, directory=True)
        try:
            path.mkdir(mode=mode)
            policy.sync(path.parent)
        except FileExistsError:
            pass
    policy.secure(path, directory=True)
    info = path.lstat()
    policy.require(stat.S_IMODE(info.st_mode) == mode, "An installer owner directory has unexpected permissions.")


@contextmanager
def installation_locks(policy, root=Path("/")):
    """Same lock order as the app updater; hold it through the entire APT child."""
    update_state = root / policy.STATE.lstrip("/")
    make_directory(policy, update_state, 0o700)
    with ExitStack() as locks:
        locks.enter_context(policy.lock(update_state / "lock", create=True))
        # Every header mutation takes this outer setup lock. Create the canonical
        # empty lock on first install as well, so a new owner cannot race APT.
        base = root / "var/lib/quartermaster"
        make_directory(policy, base, 0o755)
        setup = base / "scout-gpio-setup"
        make_directory(policy, setup, 0o700)
        setup_lock = setup / "lock"
        marker = b"quartermaster-scout-gpio-setup-v1\n"
        if not os.path.lexists(setup_lock):
            policy.require(not os.path.lexists(setup / "receipt.json"),
                           "An existing setup operation is missing its owner lock; review it before updating.")
            try:
                fd = os.open(setup_lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            except FileExistsError:
                pass
            else:
                with os.fdopen(fd, "wb") as output:
                    output.write(marker)
                    output.flush()
                    os.fsync(output.fileno())
                policy.sync(setup)
        for name, expected, record in (
                ("/var/lib/quartermaster/scout-gpio-setup/lock", marker, "receipt.json"),
                ("/var/lib/quartermaster/cap-profile-switch/lock", marker, "receipt.json"),
                ("/run/quartermaster/cap-runtime/lock", b"quartermaster-cap-runtime-v1\n", "receipt.json"),
                (policy.CAP_PREFERENCE + "/lock", (policy.PREFERENCE_TOOL + "\n").encode(), "preference.json")):
            path = root / name.lstrip("/")
            policy.require(not os.path.lexists(path.parent / record) or os.path.lexists(path),
                           "An existing cap operation is missing its owner lock; review it before updating.")
            if os.path.lexists(path):
                policy.require(policy.read(path, maximum=128) == expected, "An existing cap owner lock has changed.")
                policy.require(stat.S_IMODE(path.stat().st_mode) == 0o600, "A cap owner lock has unexpected permissions.")
                locks.enter_context(policy.lock(path, flock=True))
        yield


def install(package_path, platform, *, repair=False, policy=None, root=Path("/"), run=None):
    if os.geteuid() != 0:
        raise ValueError("Administrative package installation required")
    policy = policy or update_policy()
    run = run or policy.command
    package_path = Path(package_path).absolute()
    package = "quartermaster-pi" if platform == "pi" else "quartermaster"
    opposite = "quartermaster" if platform == "pi" else "quartermaster-pi"
    code, raw = run(["/usr/bin/dpkg-deb", "--field", str(package_path), "Version"])
    version = raw.decode().strip()
    policy.require(code == 0 and re.fullmatch(r"[0-9][A-Za-z0-9.+:~\-]{0,79}", version), "Invalid bundled package version.")
    identity = types.SimpleNamespace(identity=lambda target, value: (package, None, package_path.name))
    fields = policy.metadata(package_path, platform, version, identity, run)
    digest = hashlib.sha256(policy.read_stable(package_path, maximum=256 << 20)).hexdigest()
    payload = policy.contents(package_path, platform, package_path.parent, int(fields["Installed-Size"]), run)
    with installation_locks(policy, root):
        ensure_app_closed()
        policy.active_users(root)
        check_transaction(repair=repair, policy=policy, root=root)
        # Do not bypass an interrupted in-app update through another frontend.
        journal = root / policy.STATE.lstrip("/") / "journal.json"
        if os.path.lexists(journal):
            value = json.loads(policy.read(journal), object_pairs_hook=policy.unique)
            policy.require(type(value) is dict and set(value) == {"schema", "transaction", "platform", "package",
                           "previous_version", "version", "sha256", "phase"}
                           and type(value["schema"]) is int and value["schema"] == 1
                           and value["phase"] == "completed" and value["platform"] in ("pi", "cardputer")
                           and value["package"] == ("quartermaster-pi" if value["platform"] == "pi" else "quartermaster")
                           and type(value["transaction"]) is str and re.fullmatch("[0-9a-f]{32}", value["transaction"])
                           and type(value["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", value["sha256"])
                           and all(type(value[key]) is str and re.fullmatch(r"[0-9][A-Za-z0-9.+:~\-]{0,79}", value[key])
                                   for key in ("previous_version", "version")),
                           "An in-app update is unfinished; review its retained journal first.")
        installed = policy.packages(run)
        policy.require(not policy.installed(installed, opposite), "The other Quartermaster platform is installed.")
        current = policy.installed(installed, package)
        policy.require(len(current) <= 1 and (not current or current[0][1:3] == ("all", "install ok installed")),
                       "The installed Quartermaster package needs manual review.")
        policy.require(not current or not policy.compare(current[0][0], "gt", version, run),
                       "The bundled package would downgrade Quartermaster.")
        display = root / "etc/quartermaster/display"
        if platform == "pi" and os.path.lexists(display):
            policy.display_preflight(root, platform, payload, run)
        policy.runtime_compatibility(root, platform, payload)
        policy.preference_compatibility(root, platform, payload)
        saved = protection(policy, root)
        expected = dict(saved)
        if platform == "pi":
            for name, mode in (("etc/quartermaster/display", 0o644), (policy.AUTHORIZATION.lstrip("/"), 0o440)):
                path = str(root / name)
                if saved[path] is None:
                    expected[path] = [0, 0, mode, hashlib.sha256(payload[name]).hexdigest()]
        previous = begin(repair=repair)
        record = dict(schema=1, phase="installing", platform=platform, version=version, sha256=digest,
                      before=saved, after=expected)
        save_transaction(policy, record)
        ensure_app_closed()
        policy.active_users(root)
        policy.runtime_compatibility(root, platform, payload)
        policy.preference_compatibility(root, platform, payload)
        policy.require(protection(policy, root) == saved and policy.packages(run) == installed,
                       "Settings or package state changed before installation.")
        policy.require(hashlib.sha256(policy.read_stable(package_path, maximum=256 << 20)).hexdigest() == digest,
                       "The bundled package changed during inspection.")
        code, output = run(["/usr/bin/apt-get", "-y", "--no-remove", "--no-install-recommends",
                           "-o", "Dpkg::Options::=--force-confold", "--reinstall", "install", str(package_path)],
                          timeout=900, maximum=16 << 20)
        if output:
            print(output.decode(errors="replace"), end="", flush=True)
        policy.require(code == 0, "Package installation did not complete; keep the app closed and use --repair after reviewing APT.")
        after = policy.installed(policy.packages(run), package)
        policy.require(len(after) == 1 and after[0][:3] == (version, "all", "install ok installed"),
                       "The requested package did not reach configured state.")
        launcher = root / ("usr/bin/quartermaster" if platform == "pi" else "usr/share/APPLaunch/bin/quartermaster")
        policy.require(launcher.is_file() and os.access(launcher, os.X_OK), "The installed launcher is missing.")
        policy.require(protection(policy, root) == expected, "Protected settings or boot files changed during installation.")
        policy.runtime_compatibility(root, platform, payload)
        policy.preference_compatibility(root, platform, payload)
        policy.active_users(root)
        save_transaction(policy, dict(record, phase="verified"))
        finish(previous)
        check_transaction(policy=policy, root=root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after", "check", "install"))
    parser.add_argument("snapshot", type=Path, nargs="?")
    parser.add_argument("--repair", action="store_true")
    parser.add_argument("--target", choices=("pi", "cardputer"))
    args = parser.parse_args()
    if ((args.phase == "check") != (args.snapshot is None)
            or args.repair and args.phase not in ("before", "install")
            or (args.phase == "install") != (args.target is not None)):
        parser.error("before/after need a snapshot; install needs a package and --target; --repair applies to before/install")
    try:
        if args.phase == "before":
            data = begin(repair=args.repair)
            fd = os.open(args.snapshot, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="ascii") as stream:
                json.dump(data, stream, separators=(",", ":"))
                stream.write("\n")
        elif args.phase == "after":
            finish(json.loads(limited(args.snapshot, 4096)))
        elif args.phase == "install":
            install(args.snapshot, args.target, repair=args.repair)
        else:
            check_transaction()
            check_pending()
    except Deferred as exc:
        print(str(exc), file=sys.stderr)
        return exc.code
    except RuntimeError as exc:
        print(str(exc)[:500] or "The package safety check did not complete.", file=sys.stderr)
        return 74
    except (OSError, ValueError, UnicodeError, subprocess.SubprocessError):
        print("Could not verify Quartermaster/helper state. Keep the app closed and inspect the setup log before retrying.",
              file=sys.stderr)
        return 74
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
