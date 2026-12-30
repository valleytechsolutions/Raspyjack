# Quartermaster source and rebuild instructions

RaspyJack builds Debian package version 1.5.16 for CardputerZero and DIY Raspberry Pi from the exact pinned upstream source below. All 691 imported upstream files retain their Git blobs and file modes. Integration-owned provenance, credits, notices and Git attributes are listed separately in this directory.

An installed official 1.5.16 release and this bundle have the same version, so neither replaces the other. Older packages, including 1.5.15 and the 1.5.16 test candidates, receive an update offer. Declining opens the installed version if its display integration is compatible; newer packages are never downgraded. Both Waveshare profiles require the installed Pi package's display bridge. A failed preflight leaves RaspyJack's LCD and buttons owned by the parent and reports the repair needed.

| Source | Commit |
| --- | --- |
| Quartermaster 1.5.16 | [c65f9ad](https://github.com/valleytechsolutions/Quartermaster/tree/c65f9adb845623b8a903fcfee475b25e53612c4a) |

Upstream source tree: `91e3fd4b17b4a19ffe9d09af0ccae95aa4008341`.

The bundle includes the application, node firmware/source, package builder, packaging files, guides and sample screenshots. Existing wardrive, Recon, standalone Fox hunt, radios, uploads and saved settings remain available. [CardputerZero release](https://github.com/valleytechsolutions/Quartermaster/releases/tag/v1.5.16) · [DIY release](https://github.com/valleytechsolutions/Quartermaster/releases/tag/pi-v1.5.16) · [Upstream changelog](https://github.com/valleytechsolutions/Quartermaster/blob/c65f9adb845623b8a903fcfee475b25e53612c4a/CHANGELOG.md)

## Build the packages

On Debian, run either command from the RaspyJack repository. Each prints its output path and builds without installing:

    bash scripts/install_quartermaster.sh --target pi --build-only /tmp/quartermaster-build
    bash scripts/install_quartermaster.sh --target cardputer --build-only /tmp/quartermaster-build

The vendor snapshot contains the package sources and Scout compiled-profile/equivalence checks. Use the [full pinned upstream checkout](https://github.com/valleytechsolutions/Quartermaster/tree/c65f9adb845623b8a903fcfee475b25e53612c4a) for the complete Python test suite, browser flasher generator and other developer tools referenced by upstream guides; those are not all vendored here.

## Platform scope and acceptance

The launcher hands the screen and controls to the installed app and returns them to RaspyJack on exit. CardputerZero, the Waveshare 1.44inch HAT and Waveshare 1.3inch HAT retain separate platform handling. The documented Quartermaster 1.5.7 CardputerZero setup passed a Scout/GPS recording, save, return to RaspyJack and second-launch check. Those results are not a new 1.5.16 hardware acceptance claim. The two Waveshare hardware handoffs still need physical acceptance. [RaspyJack Scout integration and status](../../docs/scout-cap.md)

Scout Cap is CardputerZero-only. The separate GPIO image uses the seated top connector for C5 data while GPS retains its own UART. First installation or a firmware-family change requires explicit Scout selection and detached USB flashing; ordinary updates retain the detected family. Package installation does not run the opt-in persistent boot setup. The setup helper checks the supported kernel/overlays, preserves the original configuration and offers exact-owned rollback. Legacy factory PING/PONG checks remain an identification path. The separate approved Companion 0.4.1 / SYNC-2W v4 profile is described below. [Scout Cap](docs/Scout-Cap.md) · [GPIO installation and limits](docs/Scout-GPIO-Flow.md) · [Protocol reference](docs/Scout-GPIO-Protocol.md)

The GPIO image passed idle checks, persistent normal-boot setup, repeated app connections, standalone recording with USB adapter removal/reinsertion, and the CardputerZero RaspyJack handoff above. These results cover one tested system's scanner setup, not every accessory combination. The mixed WiGLE rows do not establish Scout-specific row attribution. Recon, wireless-hub traffic and broader loads remain physically unverified. A dedicated hub does not scan locally; GPIO relay observations without bounded upstream timing remain unplaced. The imported upstream guides retain their release-time acceptance statements; the integration guide records later RaspyJack checks.

PALPack, BabelFin and CardConverter V2 apply only to CardputerZero. Rotation applies only to the two Waveshare profiles; HG status additionally requires Raspberry Pi Zero 2 W. These expansion profiles and both DIY images retain their physical acceptance limits. [PALPack](docs/guide/palpack.md) · [HG HAT and rotation](docs/hg-hat.md)

Optional full-channel USB monitoring retains its saved/default choices and does not promise higher network counts. Supported channels depend on the adapter, driver and country. RTL-SDR remains the default aircraft source; HackRF ADS-B remains explicit and experimental. Ordinary CardputerZero alert buffering and volume changes still need speaker acceptance under hardware load.

The 1.5.16 bundle includes the core language catalog and font notices. All non-English packs remain draft; software coverage and rendering checks do not replace fluent-speaker review or physical-display acceptance. [Language guide](docs/guide/languages.md) · [Language font provenance](quartermaster/assets/fonts/LANGUAGE-FONTS.md)

## Integration validation

The 1.5.16 integration passed **73 tests with no skips** in the isolated Linux validation environment: 55 launcher, Waveshare and installer checks, 12 Scout helper checks and 6 shared input-return checks. Both Waveshare sizes and flip settings exercised the extracted Pi package renderer with injected peripherals. These checks do not establish physical display, Scout, GPS, radio reception, speaker or remote-service acceptance.

The final follow-up changes only the store description and two guide sentences. The 73-test integration result above applies to byte-identical runtime, launcher, installer and test code; those tests were not rerun for text-only changes. Both package comparisons below were repeated against the final pinned source.

Both package targets matched independent builds of the pinned upstream source in installed bytes, file types, permissions, owners, links and control files. CardputerZero: 508 filesystem and 4 control members. Pi: 376 filesystem and 5 control members. All 691 imported source blobs and modes match the pinned commit. Archive compression and timestamps were excluded. [Waveshare setup and repair](../../docs/quartermaster-waveshare.md).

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
