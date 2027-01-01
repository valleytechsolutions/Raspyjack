# Quartermaster on the Waveshare HATs

RaspyJack launches the full Quartermaster Pi app on both supported joystick displays:

| RaspyJack display profile | Hardware | Native image |
| --- | --- | --- |
| `ST7735_128` | Waveshare 1.44-inch LCD HAT | 128 × 128 |
| `ST7789_240` | Waveshare 1.3-inch LCD HAT | 240 × 240 |

This integration uses `quartermaster-pi`. CardputerZero uses the separate `quartermaster` package, framebuffer and keyboard handoff. Scout Cap is a CardputerZero accessory and is not enabled by these DIY changes.

This checkout builds Pi package 1.5.20 locally from the pinned CardputerZero 1.5.20 source. Official standalone DIY package and image downloads remain at [Pi 1.5.18](https://github.com/valleytechsolutions/Quartermaster/releases/tag/pi-v1.5.18). Installing this bundle does not publish or reflash an official Pi image.

## Install and open

1. Confirm that RaspyJack's own menu and joystick work with the selected display profile. Update RaspyJack as a complete installation: the menu, LCD driver and Quartermaster payload must come from the same revision. Updating only the Quartermaster Debian package cannot add a missing RaspyJack display bridge.
2. Open **Payload → reconnaissance → Quartermaster**. Accept the install or update prompt when offered. The installer builds the Pi package from the included, pinned Quartermaster source. APT may download its dependencies. Setup grants the regular login account hardware/radio access; it does not replace RaspyJack's boot application.
3. RaspyJack checks that `quartermaster-pi` is installed and that its display bridge imports successfully under the selected login account. It keeps its existing display and buttons while doing this. A failed check displays an error and leaves the menu usable.
4. Wait for Quartermaster to open. Before its first complete frame, **K2** cancels startup; otherwise a missing first frame times out after 45 seconds. After the first frame, K2 is Quartermaster's normal Back control and does not forcibly terminate a recording.

Press the joystick or K1 to select, K2 to go back, tap K3 for Home, and hold K3 for actions or text entry. To leave, return to Quartermaster's home screen, press K2 or Esc, select **Quit**, and confirm. A recording must finish saving before exit. RaspyJack redraws its menu and accepts fresh key presses. A second launch uses the same account, saved settings and logs.

Quartermaster 1.5.11 replaces the DIY main-menu grid with a compact list and bounded paging on both HAT sizes. The live wardrive shows Wi-Fi, Bluetooth and their combined total while retaining GPS/timer status, receiver counts, alerts and detailed lists. LoRa-only recordings keep their own node/packet counters. These display changes do not alter CardputerZero's layout or RaspyJack's ownership of the HAT.

Recording without GPS remains Off by default. The optional modes keep unlocated observations in a local summary and, when selected, local row files. Missing summary positions stay blank; local row files contain no position columns. These files have no upload destination and do not relax the fix requirement for geolocated WiGLE rows. [Local recording choices](../vendor/quartermaster/docs/guide/local-recordings.md).

The account is the sudo caller, the sole regular login on a service installation, or the user explicitly selected by `RJ_QUARTERMASTER_USER`. Quartermaster records under `~/quartermaster/logs/` in that account. Do not run a second Quartermaster process alongside the payload.

New to a feature? [New features, step by step](../vendor/quartermaster/docs/guide/new-features.md) has short directions,
and [Quartermaster in RaspyJack](../vendor/quartermaster/docs/guide/raspyjack.md) covers installing, updating and leaving.

## USB Wi-Fi bands and 6 GHz

The Waveshare display profile does not limit Wi-Fi to 2.4 or 5 GHz. The Pi package includes the same radio helper
and Wi-Fi frequency handling as the CardputerZero package. A tri-band USB adapter can use the 6 GHz channels its
model, running kernel, firmware and country configuration actually enable. A product name or a Wi-Fi 6 label alone
does not establish that those channels are available.

Check **About** for the installed Quartermaster version and **Hardware** for the adapter's reported bands and radio
status. RaspyJack builds the source bundled in its checkout; it does not automatically download the newest Quartermaster
release. From Quartermaster 1.5.17, **Settings > Check for updates** inside the app can also install a newer
verified Pi release. Stop and save any recording first, then press OK and choose **Install**. Updating the repository and accepting its package-update prompt are separate from updating only the display
payload. A newer installed official Pi package is retained rather than downgraded to the bundle.

Use the device's actual **Settings > About** version when comparing reports; an open RaspyJack pull request is not an
installed update. The bundled
[provenance](../vendor/quartermaster/PROVENANCE.md) identifies the exact source supplied by this checkout.

The 1.5.13 update adds **Settings > Diagnostics > Wi-Fi availability**, with enabled and disabled channel counts,
the cached OS country and its source, the driver and USB product ID. Hardware also shows a concise 6 GHz status.
An unavailable diagnostic remains unknown instead of proving that a band is absent. Quartermaster's own
**Settings > Country** does not set the Linux Wi-Fi country. [6 GHz checks and report details](../vendor/quartermaster/docs/guide/six-ghz.md).

When 6 GHz is missing, distinguish these cases before changing anything:

- If the kernel reports no enabled 6 GHz frequencies, the app cannot assign them. Inspect the adapter model/driver,
  kernel and firmware versions and the configured country. Use the operating system's normal setup for the actual
  location; do not substitute another country's code or enable disabled frequencies to force a result.
- If 6 GHz is available but has no observations, that does not prove a capability failure. Check whether the adapter
  is contributing scans, which scan mode owns it, and whether a known nearby 6 GHz network is receivable. Neither a
  supported-band label nor an allocation label proves reception.
- If the radio helper is missing or inaccessible, inspect package installation and the selected user's
  `quartermaster-radio` group. NetworkManager scan permission is separate. A permission rejection can affect scanning
  generally; it is not evidence that the adapter lacks 6 GHz.

Useful read-only checks, performed locally, are:

```sh
dpkg-query -W -f='${Package} ${Version}\n' quartermaster-pi network-manager iw firmware-mediatek
uname -r
iw reg get
systemctl is-active quartermaster-radio.socket quartermaster-radio.service
nmcli general permissions
```

For the relevant PHY shown by the adapter's system information, `iw phy phy0 info` lists frequencies and their
restrictions; replace `phy0` with that adapter's actual PHY. `disabled` frequencies cannot be scanned, while `no IR`
is a restriction on initiating radiation, not the same thing as an absent frequency. Quartermaster retains the
kernel's restrictions. Inspect results privately and share only the relevant version, band and error details.
[Adapter support and band choices](../vendor/quartermaster/docs/guide/wifi-adapters.md).

The radio helper notices when its installed source file changes. Once its existing clients have left and reset work
has finished, it exits so the socket can start the updated helper. The package does not forcibly interrupt its clients.
The RaspyJack installer checks that Quartermaster is closed before installing and compares the helper's actual file
contents before and after APT. Before APT starts, it saves a small administrative handoff receipt, separate from the
app's settings and recordings. When the helper contents changed, it allows up to 30 seconds for possible old helper
processes to finish naturally. This includes a helper that appeared during installation. A process proven to start
after the installed file was observed is already new; ambiguous starts remain pending. Checks use boot identity,
PID and process start time. They never kill a client, restart the service or change radio settings. Unchanged helper
contents do not cause a wait.

If cleanup has not finished, setup reports that the update is installed but cleanup is pending, and leaves
RaspyJack's menu active. A newly started idle helper can take up to 60 seconds to exit; reaching the 30-second
installation wait does not mean it is stuck. The receipt survives installer exit and package-version equality.
Every later payload launch and equal-version installer retry checks it again without adding another menu wait.
It clears only after the captured owners have exited or a reboot has removed them and the installed helper still
matches. Interrupted installation or a helper that changed again requires the explicit `--repair` command below;
PID exit alone cannot declare an unfinished package transaction successful. Receipts contain phase, file hashes
and permissions, protected paths and process/boot identities; they do not copy settings values or recordings.
They are bounded and reject unsafe ownership, permissions or links.

The installer holds the app-update and cap-owner locks until package installation and verification finish.
An active cap handoff, incomplete setup journal, or incompatible runtime/remembered-cap implementation blocks
installation before APT. Updating does not release a cap, select another profile or clear an uncertain owner.
An incoming cap-owner change requires its separately reviewed migration. The same upstream package checks
preserve the selected display, boot configuration, saved settings and remembered cap. A failed or interrupted
transaction retains its original protected-state receipt; `--repair` does not accept changed boot/settings files
as a new baseline. Review the reported conflict before trying setup again.

Finish **Stop + save** and quit every Quartermaster session before an update; immediately opening another client can
delay that idle handoff. If the app still requests a helper update afterward, close all its sessions and retry after
the previous helper has exited. Inspect the helper service's journal if it remains active unexpectedly. A normal
restart, after all recordings have saved and apps have closed, also restarts it and applies login-group changes.
Do not reboot or restart the helper during recording. An idle socket with an inactive service is normal: the service
starts when the app first needs it. Updating the app does not replace the OS kernel or its regulatory policy.

## Recording and upload controls in 1.5.16

Both display sizes keep the same launcher and input handoff. The Logs action menu adds **Upload to…** for a single destination while retaining the existing upload action. The picker identifies whether it applies to the selected log or all eligible saved logs; it does not enable automatic uploads or change other receipts.

Grouped Wi-Fi alert work has a bounded observation budget. A warning and saved counters identify checks omitted under overload, separately from recorded networks. Persistent recording storage faults can pause new recording admission with visible omission counts while scans, GPS and alerts continue. Existing channel, Monitor and GPS settings remain unchanged. Synthetic high-count results do not establish multi-hour Waveshare hardware reliability. [Performance](../vendor/quartermaster/docs/guide/performance.md) · [Uploads](../vendor/quartermaster/docs/guide/uploads.md).

## Recovery and channel status in 1.5.15

The update retains RaspyJack's display configuration and ownership handoff. Bluetooth recovery, bounded scan-timeout handling and custom-alert cleanup run within Quartermaster; they do not restart NetworkManager or change saved settings. Channel status separates recent independent internal activity from controlled assignments and keeps genuinely unserved bands visible. The internal activity is capability evidence, not proof that each channel was received. Both Waveshare profiles retain their physical acceptance limits. Scout Cap and its GPIO firmware options remain CardputerZero-only.

## USB recovery and the experimental AIO profile

The 1.5.14 bundle adds bounded recovery for qualifying disconnected USB scan stalls and balances controlled shares using repeated successful full-sweep timings. It retains regulatory and selected-band limits, the independent internal internet radio and saved Monitor settings. Recovery requires a successful full sweep before shared coverage is claimed again; it never restarts NetworkManager, reloads a driver or power-cycles USB. An Auto radio may resume ordinary independent scanning after confirmed reservation cleanup, while explicit band selections remain enforced. These software paths do not resolve every physical connection, power or firmware fault.

The bundled experimental HackerGadgets Pi 5 AIO guide applies to standalone Quartermaster DIY. Both supported display sizes require electrically isolated, remapped wiring. A directly stacked AIO HAT and Waveshare display are unsupported because pins conflict. RaspyJack owns its own display wiring, and its bridge has not been qualified for this AIO profile. Keep the existing RaspyJack display configuration; do not treat the presence of the profile source as compatibility approval. Package installation does not select the profile or change boot, GPS or GPIO configuration. [AIO setup planner and limits](../vendor/quartermaster/docs/pi5-aio-hat.md).

## Language previews

Quartermaster starts in English and retains the twelve separate non-English previews introduced in 1.5.9 under **Settings > Screen > Language**. The selected language is saved under the same login account and applies to the applicable core, node, Recon and radio screens. It does not change RaspyJack menus, input mapping, recordings, radio settings or platform availability. The translations remain drafts; both native HAT displays still need reading checks, including stop/save/discard and power instructions. [Language coverage and review](../vendor/quartermaster/docs/guide/languages.md).

## Repair an incomplete Pi installation

The Waveshare menu no longer silently falls back to opening GPIO and SPI from a second application. An old or incomplete Pi package must be updated or repaired before launch.

| On-screen result | Next step |
| --- | --- |
| Pi package missing | Install the matching Pi package through the payload. Check that the Cardputer package was not installed on the DIY Pi. |
| Pi display link missing or failed | Reinstall the matching Pi package and review the system journal for an import or permission error. |
| Pi display check timed out | Let other package operations finish and retry. Inspect the journal if it recurs. |
| No display frame / no complete frame / app exit | Review the app's startup error in the RaspyJack service journal; verify that the complete RaspyJack integration and Pi package are installed. |
| Setup failed | Review RaspyJack's payload log for the package build or APT error. |
| Quartermaster is active | Stop + save and quit the existing app before retrying setup. The initial check defers installation; the same warning can also appear if an app starts while an update finishes. |
| Update installed / Waiting for radio cleanup | Close other radio-helper clients and let cleanup finish before retrying. An idle helper can take up to 60 seconds to exit. Retrying an equal package version does not bypass this check. Do not kill an active recording. |
| Setup check failed / Run setup --repair | Keep Quartermaster closed, inspect the payload log and use the explicit repair command below. An interrupted transaction or unverifiable helper state cannot be declared complete from its version alone. |

To reinstall the version bundled with this RaspyJack checkout, close Quartermaster and run the following **from the RaspyJack installation directory**:

```sh
sudo /bin/bash scripts/install_quartermaster.sh --target pi --repair
```

The explicit repair option reinstalls an equal version or upgrades an older version. It refuses to downgrade a newer Quartermaster package and refuses to replace the other hardware variant. For a newer installed version, obtain and reinstall that same official Pi package instead. Repair preserves the device owner's Quartermaster data and existing package configuration; it does not delete recordings.

These commands inspect the package and recent service output without changing hardware:

```sh
dpkg-query -W -f='${Package} ${Version}\n' quartermaster-pi
journalctl -u raspyjack.service -b --no-pager -n 80
```

If RaspyJack was started from a terminal, inspect that terminal's output instead. Review logs locally before sharing an error report; omit upload credentials and location or observation data. Include the RaspyJack revision, Pi package version, display profile and exact error text. A blank screen alone does not establish whether the cause is a missing dependency, an older integration, a display-driver mismatch or a hardware problem.

## Display and input ownership

`payloads/reconnaissance/Quartermaster.py` creates an anonymous Unix socket pair and passes one endpoint to the regular-user app as `QUARTERMASTER_HAT_FD`. The installed `quartermaster.ui.hat_link.HatLink` uses that endpoint instead of importing the standalone HAT GPIO/SPI driver. No TCP port or filesystem socket is created.

RaspyJack owns the initialized LCD, backlight and button pins throughout the session. It accepts only complete, fixed-size native RGB frames: 49,152 bytes for 128 × 128, or 172,800 bytes for 240 × 240. Incomplete frames are never drawn. The existing LCD driver converts the image to the panel's format and retains RaspyJack's screen-flip setting. Quartermaster frames are not sent to RaspyJack's image mirror.

The parent samples its live joystick/button mapping and sends logical key bytes. Held launch keys are ignored; confirmation keys do not auto-repeat. Arrow repeat, short K3/Home and held K3/actions remain distinct. RaspyJack freezes its own refresh while the payload runs, then releases the display lock, clears old input and redraws the menu on exit or an error. An incompatible LCD call is reported instead of escaping the return path.

The first-frame deadline bounds startup failures. There is deliberately no frame-inactivity timeout after that: an unchanged menu or recording screen can be valid. Normal exit goes through Quartermaster's save/quit flow. A cancelled or failed startup closes the private connection and reaps the child process.

## Software checks and physical acceptance

Run the integration checks on Linux with Pillow and NumPy installed:

```sh
python3 -m unittest discover -s tests -p 'test_quartermaster*.py'
```

The additional Waveshare tests exercise both profiles, both flip settings and repeated launch/quit with the real Quartermaster app, `HatLink` and RaspyJack LCD driver. SPI/GPIO, radio workers, keyboard discovery and network access are replaced or blocked. The tests also cover missing/invalid Pi installations, startup timeout/cancel, partial frames, driver-call errors, and package repair without downgrades or removing the other variant. Existing tests cover the Cardputer framebuffer and keyboard return path.

To run the same app test against the package contents rather than the source tree:

```sh
package=$(python3 vendor/quartermaster/tools/build_deb.py --target pi --out build)
mkdir -p build/pi-check
dpkg-deb -x "$package" build/pi-check
RJ_QUARTERMASTER_TEST_APP="$(realpath build/pi-check/usr/lib/quartermaster/app)" \
    python3 -m unittest discover -s tests -p 'test_quartermaster*.py'
```

Package extraction performs no installation. These tests establish the software handoff and failure handling, not physical display or radio acceptance. On each real HAT, verify the initial menu, a short recording and save, return to RaspyJack, responsive controls, and a second successful launch. Check any configured display rotation separately. Hardware acceptance for this repair remains open until those checks are completed on both HATs.
