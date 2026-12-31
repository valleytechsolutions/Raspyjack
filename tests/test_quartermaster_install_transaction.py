"""Package transactions use synthetic process/state inputs and never invoke APT."""

from contextlib import contextmanager
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("transaction_guard", ROOT / "scripts/quartermaster_install_guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class Policy:
    STATE = "/var/lib/quartermaster-app-update"
    CAP_PREFERENCE = "/var/lib/quartermaster/cap-preference"
    PREFERENCE_TOOL = "quartermaster-cap-preference-v1"
    AUTHORIZATION = "/etc/sudoers.d/quartermaster-updates"

    def __init__(self, root, platform="cardputer", failure=None):
        self.root, self.platform, self.failure = root, platform, failure
        self.events, self.held, self.apt = [], [], False
        self.package = "quartermaster-pi" if platform == "pi" else "quartermaster"
        self.saved = {str(root / "boot/config.txt"): [0, 0, 0o644, "a" * 64],
                      str(root / "etc/quartermaster/display"): None,
                      str(root / self.AUTHORIZATION.lstrip("/")): None,
                      str(root / "home/pi/.config/quartermaster/config.json"): [1000, 1000, 0o600, "b" * 64]}
        self.payload = {"etc/quartermaster/display": b"st7735-128\n",
                        self.AUTHORIZATION.lstrip("/"): b"reviewed fixed policy\n"}
        self.current = {self.package: [("1.5.16", "all", "install ok installed", "")]}

    def event(self, name):
        self.events.append(name)
        if self.failure == name:
            raise RuntimeError(name)

    @staticmethod
    def require(value, reason):
        if not value:
            raise RuntimeError(reason)

    def protected(self, root):
        self.event("protected")
        return dict(self.saved)

    def active_users(self, root):
        self.event("active")

    def runtime_compatibility(self, root, platform, payload):
        self.event("runtime")

    def preference_compatibility(self, root, platform, payload):
        self.event("preference")

    def display_preflight(self, root, platform, payload, run):
        self.event("display")

    def metadata(self, *args):
        return {"Installed-Size": "123"}

    def contents(self, *args):
        return self.payload

    def packages(self, run):
        return self.current

    @staticmethod
    def installed(rows, name):
        return rows.get(name, [])

    @staticmethod
    def compare(left, operation, right, run):
        return left > right

    @staticmethod
    def read_stable(path, **kwargs):
        return Path(path).read_bytes()

    read = read_stable
    unique = staticmethod(guard.unique_fields)

    def run(self, args, **kwargs):
        if args[0] == "/usr/bin/dpkg-deb":
            return 0, b"1.5.17\n"
        if args[0] != "/usr/bin/apt-get":
            raise AssertionError(args)
        self.apt = True
        self.require(self.held == ["update", "setup", "selector", "runtime", "preference"], "Owner locks missing during APT")
        self.event("apt")
        self.current = {self.package: [("1.5.17", "all", "install ok installed", "")]}
        self.require("--no-remove" in args and "--no-install-recommends" in args and "--reinstall" in args
                     and "Dpkg::Options::=--force-confold" in args, "Package manager protections missing")
        if self.platform == "pi":
            for name, mode in (("etc/quartermaster/display", 0o644), (self.AUTHORIZATION.lstrip("/"), 0o440)):
                key = str(self.root / name)
                if self.saved[key] is None:
                    self.saved[key] = [0, 0, mode, hashlib.sha256(self.payload[name]).hexdigest()]
        if self.failure == "settings-changed":
            self.saved[str(self.root / "boot/config.txt")] = [0, 0, 0o644, "c" * 64]
        return (1 if self.failure == "apt-exit" else 0), b""

    @contextmanager
    def locks(self, policy, root):
        self.held[:] = ["update", "setup", "selector", "runtime", "preference"]
        self.events.append("lock")
        try:
            yield
        finally:
            self.events.append("unlock")
            self.held.clear()


class TransactionTests(unittest.TestCase):
    def execute(self, root, policy, *, repair=False):
        package = root / "package.deb"
        package.write_bytes(b"bounded fake package")
        launcher = root / ("usr/bin/quartermaster" if policy.platform == "pi" else "usr/share/APPLaunch/bin/quartermaster")
        launcher.parent.mkdir(parents=True)
        launcher.write_text("#!/bin/sh\n")
        launcher.chmod(0o755)
        previous = {"schema": 1, "sha256": None, "helper": None}
        with patch.object(guard.os, "geteuid", create=True, return_value=0), \
                patch.object(guard, "installation_locks", side_effect=policy.locks), \
                patch.object(guard, "ensure_app_closed"), \
                patch.object(guard, "check_transaction") as check, \
                patch.object(guard, "begin", return_value=previous) as begin, \
                patch.object(guard, "save_transaction") as save, \
                patch.object(guard, "finish") as finish:
            try:
                guard.install(package, policy.platform, repair=repair, policy=policy, root=root, run=policy.run)
            finally:
                self.check, self.begin, self.save, self.finish = check, begin, save, finish

    def test_success_holds_owners_through_install_checks_and_radio_cleanup(self):
        for platform in ("cardputer", "pi"):
            with self.subTest(platform=platform), tempfile.TemporaryDirectory() as folder:
                policy = Policy(Path(folder), platform)
                self.execute(Path(folder), policy)
                self.assertTrue(policy.apt)
                self.assertEqual(policy.events[0:2], ["lock", "active"])
                self.assertEqual(policy.events[-1], "unlock")
                self.assertFalse(policy.held)
                self.assertEqual([call.args[1]["phase"] for call in self.save.call_args_list], ["installing", "verified"])
                self.finish.assert_called_once()
                self.assertEqual(self.check.call_count, 2)

    def test_active_cap_journal_or_implementation_mismatch_prevents_apt_and_receipt(self):
        for failure in ("active", "runtime", "preference", "protected"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as folder:
                policy = Policy(Path(folder), failure=failure)
                with self.assertRaisesRegex(RuntimeError, failure):
                    self.execute(Path(folder), policy)
                self.assertFalse(policy.apt or policy.held)
                self.begin.assert_not_called()
                self.save.assert_not_called()

    def test_interrupted_install_or_changed_settings_never_reaches_verified_or_clears_radio_receipt(self):
        for failure in ("apt", "apt-exit", "settings-changed"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as folder:
                policy = Policy(Path(folder), failure=failure)
                with self.assertRaises(RuntimeError):
                    self.execute(Path(folder), policy)
                self.assertTrue(policy.apt)
                self.assertFalse(policy.held)
                self.assertEqual([call.args[1]["phase"] for call in self.save.call_args_list], ["installing"])
                self.finish.assert_not_called()

    def test_foreign_platform_and_newer_installed_package_are_rechecked_under_lock(self):
        for installed in ({"quartermaster-pi": [("1.5.16", "all", "install ok installed", "")]},
                          {"quartermaster": [("1.5.18", "all", "install ok installed", "")]},
                          {"quartermaster": [("1.5.16", "all", "hold ok installed", "")]}):
            with self.subTest(installed=installed), tempfile.TemporaryDirectory() as folder:
                policy = Policy(Path(folder))
                policy.current = installed
                with self.assertRaises(RuntimeError):
                    self.execute(Path(folder), policy)
                self.assertFalse(policy.apt)

    def test_existing_pi_display_is_checked_before_receipt(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            display = root / "etc/quartermaster/display"
            display.parent.mkdir(parents=True)
            display.write_text("st7789-240\n")
            policy = Policy(root, "pi", failure="display")
            with self.assertRaisesRegex(RuntimeError, "display"):
                self.execute(root, policy)
            self.assertFalse(policy.apt)
            self.save.assert_not_called()

    def test_uncertain_app_update_cannot_be_bypassed_by_raspyjack_repair(self):
        for value in ({"phase": "installing"}, {"phase": "completed"}):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                journal = root / "var/lib/quartermaster-app-update/journal.json"
                journal.parent.mkdir(parents=True)
                journal.write_text(json.dumps(value))
                policy = Policy(root)
                with self.assertRaisesRegex(RuntimeError, "in-app update"):
                    self.execute(root, policy, repair=True)
                self.assertFalse(policy.apt)


class ProtectedReceiptTests(unittest.TestCase):
    def record(self, phase="installing"):
        state = {"/boot/config.txt": [0, 0, 0o644, "a" * 64], "/etc/quartermaster/display": None}
        return dict(schema=1, phase=phase, platform="pi", version="1.5.17", sha256="b" * 64,
                    before=state, after={**state, "/etc/quartermaster/display": [0, 0, 0o644, "c" * 64]})

    def test_strict_schema_and_duplicate_fields(self):
        record = self.record()
        self.assertTrue(guard.valid_transaction(record))
        for changed in ({"schema": True}, {"phase": "done"}, {"platform": "other"}, {"sha256": "x"},
                        {"before": {"relative": None}}, {"after": {"/boot/config.txt": None}},
                        {"version": "1.5.17\ncommand"}):
            self.assertFalse(guard.valid_transaction({**record, **changed}))
        with self.assertRaises(ValueError):
            json.loads('{"schema":1,"schema":1}', object_pairs_hook=guard.unique_fields)

    def test_pending_install_blocks_normal_launch_before_any_policy_load(self):
        with patch.object(guard, "read_transaction", return_value=self.record()), \
                patch.object(guard, "update_policy") as policy, self.assertRaises(guard.Deferred):
            guard.check_transaction()
        policy.assert_not_called()

    def test_repair_preserves_original_boot_and_settings_baseline(self):
        record = self.record()
        for state in (record["before"], record["after"]):
            with patch.object(guard, "read_transaction", return_value=record), \
                    patch.object(guard, "protection", return_value=state):
                guard.check_transaction(repair=True, policy=object())
        changed = {**record["after"], "/boot/config.txt": [0, 0, 0o644, "d" * 64]}
        with patch.object(guard, "read_transaction", return_value=record), \
                patch.object(guard, "protection", return_value=changed), self.assertRaises(guard.Deferred):
            guard.check_transaction(repair=True, policy=object())

    def test_verified_record_is_not_cleared_if_protected_paths_change(self):
        record = self.record("verified")
        for observed in ({**record["after"], "/home/new/.config/quartermaster/config.json": None},
                         {"/boot/config.txt": record["after"]["/boot/config.txt"]}):
            with patch.object(guard, "read_transaction", return_value=record), \
                    patch.object(guard, "protection", return_value=observed), self.assertRaises(guard.Deferred):
                guard.check_transaction(policy=object())

    @unittest.skipUnless(os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() == 0,
                         "Linux root ownership and no-follow semantics")
    def test_protected_receipt_rejects_redirection_and_unsafe_owner(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(guard, "secure_parents"):
            path = Path(folder) / "transaction.json"
            path.write_text(json.dumps(self.record()))
            path.chmod(0o600)
            self.assertEqual(guard.read_transaction(path), self.record())
            path.chmod(0o666)
            with self.assertRaises(ValueError):
                guard.read_transaction(path)
            path.chmod(0o600)
            link = path.with_name("link")
            link.symlink_to(path)
            with self.assertRaises(OSError):
                guard.read_transaction(link)
            path.write_bytes(b" " * (guard.LIMIT + 1))
            with self.assertRaises(ValueError):
                guard.read_transaction(path)


@unittest.skipUnless(os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() == 0,
                     "Linux root-owned synthetic lock fixtures")
class RealOwnerLockTests(unittest.TestCase):
    def policy(self, root):
        policy = guard.update_policy()
        original = policy.secure
        # Preserve production ownership/type checks within a synthetic root.
        policy.secure = lambda path, **kwargs: original(path, root=root, **kwargs)
        return policy

    def fixture(self, root):
        (root / "var/lib").mkdir(parents=True)
        paths = []
        for name, marker, mode in (
                ("var/lib/quartermaster/cap-profile-switch", "quartermaster-scout-gpio-setup-v1", 0o700),
                ("run/quartermaster/cap-runtime", "quartermaster-cap-runtime-v1", 0o755),
                ("var/lib/quartermaster/cap-preference", "quartermaster-cap-preference-v1", 0o755)):
            directory = root / name
            directory.mkdir(mode=mode, parents=True)
            path = directory / "lock"
            path.write_text(marker + "\n")
            path.chmod(0o600)
            paths.append(path)
        return paths

    def blocked(self, path, flock=True):
        code = "import fcntl,sys\nf=open(sys.argv[1], 'r+')\ntry:\n " + (
            "fcntl.flock" if flock else "fcntl.lockf") + "(f,fcntl.LOCK_EX|fcntl.LOCK_NB)\nexcept BlockingIOError:\n sys.exit(17)\n"
        return subprocess.run([sys.executable, "-I", "-c", code, str(path)], timeout=5, check=False).returncode == 17

    def test_all_canonical_owner_locks_are_held_against_another_process_until_exit(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            paths = self.fixture(root)
            policy = self.policy(root)
            setup = root / "var/lib/quartermaster/scout-gpio-setup/lock"
            update = root / "var/lib/quartermaster-app-update/lock"
            with guard.installation_locks(policy, root):
                self.assertTrue(self.blocked(update, flock=False))
                for path in [setup, *paths]:
                    self.assertTrue(self.blocked(path), str(path))
                self.assertEqual(setup.read_bytes(), b"quartermaster-scout-gpio-setup-v1\n")
            for path in [setup, *paths]:
                self.assertFalse(self.blocked(path))
            self.assertFalse(self.blocked(update, flock=False))

    def test_missing_setup_lock_is_never_fabricated_over_an_existing_owner(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.fixture(root)
            setup = root / "var/lib/quartermaster/scout-gpio-setup"
            setup.mkdir(mode=0o700)
            (setup / "receipt.json").write_text('{"state":"enabled"}')
            with self.assertRaisesRegex(RuntimeError, "missing its owner lock"):
                with guard.installation_locks(self.policy(root), root):
                    self.fail("Missing setup owner was accepted")
            self.assertFalse((setup / "lock").exists())

    def test_contended_cap_owner_prevents_entering_transaction_and_releases_outer_lock(self):
        import fcntl
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            paths = self.fixture(root)
            with paths[-1].open("r+") as owner:
                fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
                with self.assertRaisesRegex(RuntimeError, "operation is running"):
                    with guard.installation_locks(self.policy(root), root):
                        self.fail("Competing remembered-cap operation was accepted")
            self.assertFalse(self.blocked(root / "var/lib/quartermaster-app-update/lock", flock=False))

    def test_interrupted_preference_is_rejected_by_the_actual_upstream_journal_policy(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.fixture(root)
            path = root / "var/lib/quartermaster/cap-preference/preference.json"
            path.write_text('{"phase":"preparing"}')
            path.chmod(0o600)
            with guard.installation_locks(self.policy(root), root):
                with self.assertRaisesRegex(RuntimeError, "unfinished cap"):
                    self.policy(root).journals(root)


if __name__ == "__main__":
    unittest.main()
