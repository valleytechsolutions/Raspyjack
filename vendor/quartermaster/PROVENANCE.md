# Quartermaster source and rebuild instructions

RaspyJack builds Debian package version 1.5.21 for CardputerZero and Raspberry Pi from the exact pinned CardputerZero source below. All 789 imported upstream files retain their Git blobs and file modes. Integration-owned provenance, credits, notices and Git attributes are listed separately in this directory. The Pi package uses the same source. Official standalone DIY package and image downloads remain at 1.5.18.

RaspyJack keeps an installed 1.5.21 or newer package. It offers an update for older versions, including 1.5.20 and prereleases of 1.5.21. Declining opens the installed version if its display integration is compatible. Both Waveshare profiles require the installed Pi package's display bridge. A failed preflight leaves RaspyJack's LCD and buttons owned by the parent and reports the repair needed.

| Source | Commit |
| --- | --- |
| Quartermaster 1.5.21, CardputerZero source tag | [b1641a1](https://github.com/valleytechsolutions/Quartermaster/tree/b1641a1f9c07790a1ffc7caf333627a94f35d6c9) |

Upstream source tree: `625a83ed74724a4a45560c795d27a03b9bdcd31e`.

The bundle includes the application, node firmware/source, package builder, packaging files, guides and sample screenshots. Existing wardrive, Recon, standalone Fox hunt, radios, uploads and saved settings remain available. [Official CardputerZero 1.5.21 release](https://github.com/valleytechsolutions/Quartermaster/releases/tag/v1.5.21) · [CardputerZero source tag](https://github.com/valleytechsolutions/Quartermaster/tree/v1.5.21) · [Existing official DIY 1.5.18 release](https://github.com/valleytechsolutions/Quartermaster/releases/tag/pi-v1.5.18) · [Upstream changelog](https://github.com/valleytechsolutions/Quartermaster/blob/b1641a1f9c07790a1ffc7caf333627a94f35d6c9/CHANGELOG.md)

The [published CardputerZero package](https://github.com/valleytechsolutions/Quartermaster/releases/download/v1.5.21/quartermaster_1.5.21_all.deb) is 7,564,220 bytes, with SHA-256 `1c65fb2bf71a3fc9f80b4374c7d0e5f3cd40e39bf5a02297f15bdab2742fa19d`. Its [build receipt](https://github.com/valleytechsolutions/Quartermaster/releases/download/v1.5.21/quartermaster-build.json) identifies the same source and workflow commit shown above. [Release build](https://github.com/valleytechsolutions/Quartermaster/actions/runs/53233089431) · [Published checksums](https://github.com/valleytechsolutions/Quartermaster/releases/download/v1.5.21/SHA256SUMS). The vendored build matches the official package across all 611 filesystem entries and four control entries, including bytes, types, permissions, ownership and links; archive compression, member order and timestamps are excluded.

## Build the packages

On Debian, run either command from the RaspyJack repository. Each prints its output path and builds without installing:

    bash scripts/install_quartermaster.sh --target pi --build-only /tmp/quartermaster-build
    bash scripts/install_quartermaster.sh --target cardputer --build-only /tmp/quartermaster-build

The vendor snapshot contains the package sources and Scout compiled-profile/equivalence checks. Use the [full pinned upstream checkout](https://github.com/valleytechsolutions/Quartermaster/tree/b1641a1f9c07790a1ffc7caf333627a94f35d6c9) for the complete Python test suite, browser flasher generator and other developer tools referenced by upstream guides; those are not all vendored here. Building the Pi target does not publish a new official Pi package or image.

## Platform scope and acceptance

The launcher hands the screen and controls to the installed app and returns them to RaspyJack on exit. CardputerZero, the Waveshare 1.44inch HAT and Waveshare 1.3inch HAT retain separate platform handling. The documented Quartermaster 1.5.7 CardputerZero setup passed a Scout/GPS recording, save, return to RaspyJack and second-launch check. Physical RaspyJack launch/return acceptance for 1.5.21 remains open on CardputerZero and both Waveshare displays. Standalone CardputerZero installation, boot and sustained-load results do not establish RaspyJack handoff acceptance. [RaspyJack Scout integration and status](../../docs/scout-cap.md)

Scout Cap is CardputerZero-only. The separate GPIO image uses the seated top connector for C5 data while GPS retains its own UART. First installation or a firmware-family change requires explicit Scout selection and detached USB flashing; ordinary updates retain the detected family. Package installation does not run the opt-in persistent boot setup. The setup helper checks the supported kernel/overlays, preserves the original configuration and offers exact-owned rollback. Legacy factory PING/PONG checks remain an identification path. The separate approved Companion 0.4.1 / SYNC-2W v4 profile is described below. [Scout Cap](docs/Scout-Cap.md) · [GPIO installation and limits](docs/Scout-GPIO-Flow.md) · [Protocol reference](docs/Scout-GPIO-Protocol.md)

The GPIO image passed idle checks, persistent normal-boot setup, repeated app connections, standalone recording with USB adapter removal/reinsertion, and the CardputerZero RaspyJack handoff above. These results cover one tested system's scanner setup, not every accessory combination. The mixed WiGLE rows do not establish Scout-specific row attribution. Recon, wireless-hub traffic and broader loads remain physically unverified. A dedicated hub does not scan locally; GPIO relay observations without bounded upstream timing remain unplaced. The imported upstream guides retain their release-time acceptance statements; the integration guide records later RaspyJack checks.

PALPack, BabelFin and CardConverter V2 apply only to CardputerZero. Rotation applies only to the two Waveshare profiles; HG status additionally requires Raspberry Pi Zero 2 W. These expansion profiles and both DIY images retain their physical acceptance limits. [PALPack](docs/guide/palpack.md) · [HG HAT and rotation](docs/hg-hat.md)

Optional full-channel USB monitoring retains its saved/default choices and does not promise higher network counts. Supported channels depend on the adapter, driver and country. RTL-SDR remains the default aircraft source; ADSBee USB and HackRF USB remain explicit receiver choices. Their supported USB paths do not imply wireless relay acceptance. Ordinary CardputerZero alert buffering and volume changes still need speaker acceptance under hardware load.

The bundle includes the core language catalog and font notices. All non-English packs remain draft; software coverage and rendering checks do not replace fluent-speaker review or physical-display acceptance. [Language guide](docs/guide/languages.md) · [Language font provenance](quartermaster/assets/fonts/LANGUAGE-FONTS.md)


## Integration validation

### Local 1.5.21 validation

On each of Python 3.11/Pillow 9.4.0/NumPy 1.24.2 and Python 3.13/Pillow 11.1.0/NumPy 2.2.4, the focused launcher, installer, Waveshare, Scout-helper and input-return checks passed **90 tests and 260 subtests**, with no skips. The Waveshare checks against the extracted Pi 1.5.21 package also passed on both interpreters: **9 tests and 45 subtests** each, with no skips. Real Unix ownership and lock fixtures ran in isolated Linux containers; hardware and package-manager results were simulated.

All **789 imported upstream files** match the release in Git content and mode, including the standalone phone-network helper. Protected credits, licenses, notices and attributes are unchanged. Both package targets were built from the vendored and standalone source under the same Python 3.13 environment, and their installed contents and metadata match:

| Package | Filesystem entries | Control entries |
| --- | ---: | ---: |
| CardputerZero | 611 | 4 |
| Raspberry Pi | 447 | 5 |

The comparisons cover file bytes, types, permissions, ownership, links and control files; compression, member order and timestamps are excluded. These are local same-source validation builds. Official standalone DIY downloads remain at [Pi 1.5.18](https://github.com/valleytechsolutions/Quartermaster/releases/tag/pi-v1.5.18). [All six core CI jobs passed](https://github.com/valleytechsolutions/Quartermaster/actions/runs/53229514076) on the same source tree as this release.

Standalone CardputerZero 1.5.21 installation, boot and one 603-second run with three ALFAs, SDR and GPS passed their checks; this does not validate RaspyJack screen/input handoff. Intentional physical unplug/replug, phone setup, Gh0st cap behavior and both Waveshare displays remain unverified. Fourth-adapter and six-peripheral testing is deferred. Steady controlled channel shares do not promise zero overlap during startup, handoffs, fallback or independent built-in scans, or a measured speed or reception gain.

### Historical 1.5.20 validation

These results refer to source `2c266b988d60246defea4c943e28745b340a5534`, not the current 1.5.21 snapshot.

On Python 3.13 with Pillow 11.1.0 and NumPy 2.2.4, the launcher, installer, display, Scout helper and input-return checks passed **90 tests and 254 subtests**. The Waveshare checks against the extracted Pi package passed **9 tests and 45 subtests**. Neither run skipped any cases. These tests use simulated hardware and package transactions.

Both packages built with `--build-only` matched standalone builds from the pinned source. The comparison covered file contents, types, permissions, ownership, link targets and control files. It excluded compression, member order and timestamps.

| Package | Filesystem entries | Control entries |
| --- | ---: | ---: |
| CardputerZero | 599 | 4 |
| Raspberry Pi | 436 | 5 |

The local CardputerZero build also matched the published package across all 599 filesystem entries and 4 control entries. The two archives have different SHA-256 values. Use the published checksum above to verify the download.

The local Pi build checks package contents only. Official DIY downloads remain at [Pi 1.5.18](https://github.com/valleytechsolutions/Quartermaster/releases/tag/pi-v1.5.18). [Upstream source checks](https://github.com/valleytechsolutions/Quartermaster/actions/runs/53183791256) cover the pinned source separately.

### Historical 1.5.19 validation

The [published CardputerZero 1.5.19 package](https://github.com/valleytechsolutions/Quartermaster/releases/tag/v1.5.19) was 7,405,700 bytes, with SHA-256 `151acfdf8f2aa04bd6700a3101f8f683b50001d67d85224848d775c6bdf45463`. Its build receipt pins source and workflow commit [875c97c](https://github.com/valleytechsolutions/Quartermaster/tree/875c97c966b85203e5fab0f672f6aa76ee706798). [Release build](https://github.com/valleytechsolutions/Quartermaster/actions/runs/53126161400) · [Published build receipt](https://github.com/valleytechsolutions/Quartermaster/releases/download/v1.5.19/quartermaster-build.json) · [Published checksums](https://github.com/valleytechsolutions/Quartermaster/releases/download/v1.5.19/SHA256SUMS)

The 1.5.19 integration passed **90 tests and 248 subtests with no skips on Python 3.13**, using Pillow 11.1.0 and NumPy 2.2.4. The checks cover launcher behavior, both Waveshare displays, installation guards and transactions, Scout helpers and shared input return. The nine Waveshare checks also passed against the extracted Pi 1.5.19 package, with 45 subtests and no skips. Root-owned synthetic receipts and interprocess locks run in the test environment; peripherals and package-manager results remain injected. These checks do not install packages or establish physical reception.

Both locally built 1.5.19 package targets matched standalone builds from the pinned source in installed bytes, file types, permissions, owners, links and control files. CardputerZero: **599 filesystem and 4 control members**. Pi: **436 filesystem and 5 control members**. All 771 imported source blobs and modes match the pinned commit. Archive compression, member order and timestamps were excluded. The Pi build is local integration validation; official standalone DIY downloads remain at 1.5.18.

The standalone CardputerZero baseline also matched the published 1.5.19 package in these payload and control fields. This establishes the same installed contents without requiring identical outer `.deb` archive hashes.

The integration workflow separately covers Python 3.11/Pillow 9.4.0/NumPy 1.24.2 and Python 3.13/Pillow 11.1.0/NumPy 2.2.4, and rejects skipped integration tests. The local 1.5.19 result above records Python 3.13 only. Physical display, Scout, GPS, radio reception, speaker, remote-service and multi-hour acceptance remain separate from these software checks. [Waveshare setup and repair](../../docs/quartermaster-waveshare.md).

### Historical 1.5.17 validation

The 1.5.17 integration passed **90 tests with no skips on each of Python 3.11 and 3.13**: 72 launcher, Waveshare and installer checks, 12 Scout helper checks and 6 shared input-return checks. The installer tests include real interprocess owner-lock contention, interrupted ownership, protected settings during repair and refusal of incompatible cap-owner state. Test peripherals and package-manager results are injected; these tests do not install packages or claim physical radio reception. The nine Waveshare checks also passed against the extracted Pi package on both interpreters, covering both display sizes and flip settings.

Both 1.5.17 package targets matched the independently built upstream packages in installed bytes, file types, permissions, owners, links and control files. CardputerZero: 595 filesystem and 4 control members. Pi: 434 filesystem and 5 control members. All 768 then-imported source blobs and modes matched commit `f01acfa95d8a96a6e743ac8ecef751b19d9a37c4`. Archive compression and timestamps were excluded. These are historical results. Physical display, Scout, GPS, radio reception, speaker, remote-service and multi-hour acceptance remain separate from these software checks. [Waveshare setup and repair](../../docs/quartermaster-waveshare.md).

The update coordinates enabled 2.4, 5 and 6 GHz frequencies among capable controlled
USB radios and supported nodes. Internal Wi-Fi keeps its independent scanning and
internet role, including its reported overlap with controlled shares. Capabilities,
country restrictions and selected bands constrain every assignment. No native ESP32
receives 6 GHz; ESP32-C5 can receive enabled 2.4/5 GHz work, while the other supported
ESP32 families remain 2.4 GHz only. Existing channel policy, Monitor choice, GPS,
Bluetooth and disabled-radio choices are preserved. Brief controlled handoff overlap
preserves coverage; missing and independent coverage stay visible.
[Channel schedules](docs/guide/channel-priority.md) · [6 GHz diagnostics](docs/guide/six-ghz.md).

Long-recording memory and display work are bounded while public CSV formats remain
compatible. Accepted records are preserved. If a persistent storage failure prevents
safe retirement, new recording admission pauses with visible omission counts; scans,
GPS and alerts continue. Saved-summary counts remain associated with original visits. Upload status can retain a previous complete display snapshot
while durable receipt saving is busy; sending and receipt validation remain strict.
Aircraft requests meet WDGWars' envelope requirements, and Wardrift parsed aircraft
are reported separately from credit, including zero credit. [Performance](docs/guide/performance.md)
· [Uploads](docs/guide/uploads.md) · [Release changes](CHANGELOG.md).

The RaspyJack installer compares helper contents around APT and preserves a bounded,
root-owned receipt when cleanup is pending or setup was interrupted. Normal launches
and equal-version retries cannot bypass it. Known old or uncertain helper identities
must finish naturally; checks use boot identity and process start time. No client is
signalled and no service is restarted. Explicit repair is required after interrupted
installation. This closes the upgrade handoff race; it does not prove the cause of a
particular 6 GHz reception report.

Previously verified Scout sessions retain bounded recovery during recording and the
required quiet wait for uncertain sessions. Existing FLOW2 firmware and GPS transport
remain available. The separate opt-in PINGEQUA Companion 0.4.1 / SYNC-2W v4 integration
includes its Python worker and constrained native C worker source. An administrator
can explicitly build and self-test the native worker; runtime ownership and source/
binary checks control selection. Profile migration, approval and detached flashing
remain explicit. Ordinary package installation performs none of those actions, and
this bundle does not establish new RaspyJack Companion/hub hardware acceptance.
[Companion setup and limits](docs/Scout-Companion.md).

## Changes in 1.5.20

USB discovery runs in the background, independently of battery checks. The app checks the most recent complete device list against connected devices and interfaces before starting. A change in devices or hub power, or an expired list, can delay startup. Auto start retries from Home when a current list is ready. Pressing a key cancels a pending attempt. Manual starts require another keypress. [USB discovery and limits](docs/guide/wifi-adapters.md)

The Linux USB driver and hub power limits are unchanged. Sustained six-port operation and GPS continuity under load still require physical testing.

## Changes in 1.5.19

Up to six eligible USB Wi-Fi adapters can share enabled channels within their capabilities and saved band choices. Additional eligible adapters wait as spares; a released seat and completed cleanup allow another to qualify. A confirmed helper-capacity refusal keeps bounded retry without consuming radio-failure attempts. Safe Auto fallback remains ordinary scanning, while explicitly selected bands wait without widening their scan. The built-in Wi-Fi keeps its independent scans and internet connection.

Discovery and replies consistently distinguish confirmed new USB attachments from replaced or uncertain identities. Top-connector USB routing verifies supply/route readback before remembering success and allows up to three attempts, at least five seconds apart. Existing cap ownership, GPS ownership, shared-supply protection, reset limits and saved Monitor choices remain. The separate connection guard supports up to eight adapters; it is not the six-seat shared-channel limit. [USB adapter limits](docs/guide/wifi-adapters.md) · [Top connector](docs/guide/top-connector.md).

These software changes do not establish a physical USB-hang fix, a six-adapter power rating, uninterrupted GPS under mixed USB load, successful electrical switching or long-drive stability. Sustained six-port use with Wi-Fi, SDR and LoRa devices still needs physical acceptance. Ordinary fallback scans, startup and handoffs can overlap.

## Changes in 1.5.18

Slow recording storage no longer blocks Wi-Fi sweep delivery; bounded recording admission still pauses visibly when storage cannot keep up. Scout delivery uses a short queue and counts readings too old to place after a long stall. Completed log parts can appear as one drive entry without changing per-file upload limits, and converted custom alert sounds are retained across restarts. These imported changes preserve their upstream acceptance limits; they do not establish new RaspyJack Scout, speaker, DIY-image or long-drive hardware results. [Performance](docs/guide/performance.md) · [Saved files](docs/guide/files.md).

## Changes in 1.5.17

The bundle adds remembered Scout/LoRa selection on the reviewed CardputerZero baseline. Switching closes and reopens the app without restarting Linux; after a normal reboot the app opens its normal menu with the header paused, and the remembered cap is activated from Hardware or Switch cap. A verified selection continues through app restarts within the same boot. Unknown or interrupted ownership pauses header use with an explanation. Header USB and C5 Serial retain separate settings. Package installation does not prepare the host, switch caps or flash firmware. [Switch cap](docs/guide/switch-cap.md).

Listen adds explicit RTL-SDR/HackRF receiver selection, native bounded-buffer HackRF FM/AM demodulation, model-specific HF choices and tuning failure checks. USB aircraft receiver labels follow the upstream recorded acceptance. Particular AM stations, the reported RTL-SDR V4L setup and wireless aircraft relay retain their own acceptance requirements; RaspyJack speaker/display combinations are not newly qualified by an upstream Cardputer test. [Listen receivers](docs/guide/listen-receivers.md) · [RTL tools](docs/guide/rtl-host-tools.md).

High-count recording and grouped-alert optimizations preserve data formats, coordinates, observation selection and alert ordering. Returning USB attachments receive a fresh scan-admission opportunity after old ownership is resolved; this does not eliminate physical power or connection faults. DIY 6 GHz diagnostics report Linux capability and software prerequisites without overriding regulatory restrictions. [Performance](docs/guide/performance.md) · [6 GHz](docs/guide/six-ghz.md).

Check for updates can install a verified newer stable package after this first installer-equipped version is reached. The in-app route preserves platform, dependencies, display, settings and idle ownership; missing dependencies require the normal administrator setup path. RaspyJack's bundled installer retains APT for dependency installation and now holds update/cap locks across that transaction. It checks incoming cap-owner compatibility and preserves a bounded protected-state receipt, including through an interrupted install. Explicit repair cannot silently replace the original settings/boot baseline. Existing radio-helper cleanup still waits for owners to exit naturally. [Setup and repair](../../docs/quartermaster-waveshare.md).

## Changes in 1.5.16

Grouped Wi-Fi alert checks have an observation budget across preparation, queued work and active checks. Overload skips whole grouped checks with explicit counters; individual recognized alerts and network recording keep separate admission. High-count synthetic conservation checks support the unchanged recording format, but do not guarantee zero field paging or unconditional alert latency. Persistent recording storage failure can pause new admission visibly until safe retirement succeeds.

Owned scan recovery ignores delayed results from retired interface incarnations. Header USB ownership guards prevent automatic LoRa probing from taking selected USB routing; uncertain rail state preserves active accessory power. These are bounded ownership corrections, not proof that earlier physical USB disconnects are cured.

Logs adds a per-platform upload picker without changing automatic-upload choices or other platforms' receipts. Unselected ADSBee hardware gets passive setup guidance. ADSBee USB and HackRF receive-only sources remain explicit and experimental; short standalone aircraft/save checks do not establish RaspyJack, wireless relay, reconnect or long-drive receiver acceptance. Listen adds a session-only speaker mute without changing recorded audio or saved volume; this does not establish that the reported FM static is fixed. Bundled node firmware is not implicitly promoted by advertised host capabilities. [Uploads](docs/guide/uploads.md) · [ADSBee](docs/guide/adsbee.md) · [Performance](docs/guide/performance.md).

## Changes in 1.5.15

Bluetooth discovery recovery, scan-timeout handling and custom-alert cleanup are bounded and preserve settings, Monitor choice and GPS ownership. Channel status distinguishes independent internal activity from genuinely unserved channels without changing exact channel ownership. An ordinary scan is not proof of reception on each channel.

Official PINGEQUA Companion 0.4.1 is a separate Scout first-install choice with explicit detached USB and erase confirmation. Legacy USB and FLOW2 profiles remain separate. Package installation does not flash Scout, approve a host profile or migrate GPIO routing. Connection errors provide bounded guidance. Scanner and Hub are separate roles. The new first-install UI and RaspyJack physical Companion path retain their hardware acceptance limits. [Scout firmware choices](docs/Scout-Cap.md).

## Changes in 1.5.14

Disconnected USB radios get bounded recovery after qualifying scan stalls, using a fresh exclusive helper lease for the same verified radio and a successful full sweep required before shared coverage returns. Connected radios, default routes and internal Wi-Fi are protected. An eligible Auto radio may restore ownership and fall back to ordinary independent scans when a shared reservation is unavailable; explicit band limits remain enforced. Completed-sweep timings guide material balance changes while preserving enabled frequencies and safe handoffs. No global NetworkManager restart, driver reload or USB power cycle is added.

Long-drive changes reduce Bluetooth snapshot retention and tracker/serializer allocation without changing recording admission, CSV bytes, synchronization cadence or final counts. They do not prove that every memory or physical storage delay is resolved. Biscuit and JCMK receiver modes preserve valid startup replies, ignore retired callbacks and protect newer queued observations from late receipts. An eligible 6 GHz USB adapter remains required; physical pairing with each receiver firmware is separate.

The experimental Pi 5 AIO source and read-only setup planner are for standalone Quartermaster DIY. The display requires electrically isolated, remapped wiring; direct stacking is unsupported. RaspyJack's display bridge has not been qualified for that wiring. This integration does not activate the profile or rewrite boot, GPS or GPIO configuration. [AIO scope and wiring](docs/pi5-aio-hat.md).

A short standalone CardputerZero check with two ALFA adapters and an LC29H GPS confirmed disjoint settled USB assignments, observations from both adapters, zero reported scan errors or GPS losses, matching saved totals and clean exit. This is not a RaspyJack hardware test or a multi-hour/30,000-network qualification. Paging was still observed, so long-drive diagnostics and physical acceptance remain necessary.

## Firmware builds and provenance

Standard ESP32-C3/C5/C6/S3 node images are 1.3.1, built with ESP-IDF 5.5.6. Scout USB is 1.3.1-scout.1; GPIO FLOW is 1.3.2-scout-gpio-exp.3 at 38400 baud. The two Scout recipes use ESP-IDF 5.5.5; the reviewed GPIO recipe additionally pins CMake 4.0.3. [Node build guide](firmware/README.md) · [Standard manifest](quartermaster/assets/node/quartermaster-node.json) · [Scout USB manifest](quartermaster/assets/node/scout/quartermaster-node.json) · [Scout GPIO manifest](quartermaster/assets/node/scout/gpio/quartermaster-node.json)

The GPIO checker establishes build equivalence against the retained hardware-tested image. It distinguishes matching executable/data content from a byte-identical rebuild and reports differences in the permitted diagnostic identity explicitly. It does not replace the bundled runtime BIN or its download checksum. The compressed diagnostic ELF is a build-only fixture outside runtime package assets. [Build-reference policy](firmware/quartermaster-node/reference/README.md)

## Licenses and credits

Quartermaster uses GPL-3.0-only. The package builder includes the GPL text, project copyright, node firmware notices and font licenses. Source attribution is retained, including PINGEQUA hardware/factory-firmware work and its upstream authors; attribution does not imply endorsement. [GPL text](LICENSE) · [Upstream credits](UPSTREAM-CREDITS.md) · [Font notices](quartermaster/assets/fonts) · [Firmware notices](quartermaster/assets/node-firmware-notices.txt)

The existing notices directory retains the historical Quartermaster MIT notice and MIT notices for credited projects:

- [ESP32 Dual Band Wardriver](https://github.com/justcallmekoko/ESP32DualBandWardriver/blob/b9745dbc15211f99320ae34e63cb174222cf19fa/LICENSE)
- [Dragon Detector](https://github.com/valleytechsolutions/Dragon-Detector/blob/b80165509e2d4b89e09aa2738bf224e118e80819/LICENSE)
- [flock-you](https://github.com/colonelpanichacks/flock-you/blob/1e814bc07ec9cd7c7580fe70b3d16237aa024b37/LICENSE)
- [LORA Tunnel](https://github.com/valleytechsolutions/LORA-Tunnel/blob/c45a40bd9a16e93f052c61ad64ec23849cfe5db7/LICENSE)
- [Quartermaster v1.2.0](https://github.com/valleytechsolutions/Quartermaster/blob/734925790cce9ebd2cacc0799706a751368ec270/LICENSE)
