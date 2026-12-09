# Changelog

All notable changes to WifiATK are documented here.

## v2.4.0 - 2026-12-08

### Added

- `--force-wps` for `attack`, `auto` and `audit`: attempt WPS even when the
  beacon does not advertise the WPS flag. This covers hidden WPS, not an AP
  where WPS is truly disabled.

### Tests

- 77 unit tests.

## v2.3.0 - 2026-12-08

### Added

- Android `cmd wifi` scan source: `start-scan` + `list-scan-results`.
  Works on Android 11+ without monitor mode.
- Termux:API `termux-wifi-scaninfo` scan source for non-root scanning.
- More Android `wpa_supplicant` control-socket directories.
- `doctor` reports which scan sources are available.

### Changed

- Scan order is now `iw` -> `iwlist` -> `wpa_cli` -> `cmd wifi` ->
  Termux:API. WifiATK keeps the first source that exposes WPS.

### Tests

- 75 unit tests.

## v2.2.1 - 2026-12-08

### Fixed

- `wifiatk root audit` and `wifiatk root auto` now confirm authorization
  before escalating, so they no longer exit silently.
- The interactive menu prints a clear terminal-required message instead of
  returning silently when `su` does not forward stdin.
- `wifiatk methods` points to `doctor --fix` when tools are missing.
- Bash completion includes `adapters`, `methods` and `audit`.

### Tests

- 72 unit tests.

## v2.2.0 - 2026-12-08

### Added

- `wifiatk methods`: attack-method matrix for internal Wi-Fi and USB
  monitor adapters. It covers WPS Pixie/PIN/PBC/NULL, reaver/bully, PMKID,
  WPA handshake, WPA3/SAE, WEP and evil-twin.
- `wifiatk audit`: ranks unlocked WPS targets (WPS 1.0 and known chipsets
  first), tries Pixie Dust, then PIN, and skips locked APs.
- `--null-pin` for the WPS PIN attack and audit.
- `docs/METHODS.md` with Wifite/WiFuX method research and honest hardware
  requirements.

### Changed

- Lockout errors stop the current target instead of hammering a locked AP.
- Menu item 10 starts the WPS audit flow.

### Tests

- 70 unit tests.

## v2.1.0 - 2026-12-08

### Added

- Native Pixie Dust: a private `wpa_supplicant` performs `wps_reg`, its
  debug log supplies the M1/M3 values, and `pixiewps` recovers the PIN.
  No monitor mode and no `reaver` required.
- `wifiatk adapters` lists interface type, phy and monitor-mode support.
- `doctor` reports Pixie Dust readiness and monitor-mode availability.
- `pixiewps` is installed from Termux's root repository by `doctor --fix`
  and the installer.
- `docs/REAVER.md` explains why reaver/bully fail on Android internal Wi-Fi.

### Changed

- Attack mode 3 is Pixie Dust again, now backed by real
  `wpa_supplicant + pixiewps` commands.
- Web dashboard has a Pixie Dust mode card.

### Tests

- 67 unit tests.

## v2.0.4 - 2026-12-07

### Fixed

- Scan now falls back to `wpa_cli scan` + `scan_results` when `iw` says
  "Interface doesn't support scanning". This is the normal Android case.
- `wpa_cli` results provide SSID, signal, security and the `[WPS]` flag.
- WifiATK brings the interface up and retries once after `svc wifi enable`.
- Scan source can now be `wpa_cli` alone, not only `iw+iwlist`.

### Tests

- 61 unit tests.

## v2.0.3 - 2026-12-07

### Fixed

- WPS detection now merges `iw`, `iwlist` and `wpa_cli scan_results`.
  Some Android drivers hide the WPS information element from `iw` while
  `iwlist` or `wpa_cli` still exposes it.
- The scan screen prints the source and WPS count, and does not ask to
  attack when there are no WPS targets.
- Doctor finds `wlan0` through `ip -o link show` when sysfs listing is
  restricted.

### Tests

- 60 unit tests.

## v2.0.2 - 2026-12-07

### Fixed

- `rfkill` is no longer a required tool. Termux does not ship an `rfkill`
  package, so `doctor --fix` no longer loops on `util-linux`.
- `wlan0` is detected through `/sys/class/net/wlan0` even when the directory
  listing is restricted.
- `doctor --fix` reports that root cannot be installed automatically.

## v2.0.1 - 2026-12-07

### Fixed

- `doctor --fix` now installs `root-repo` before `wpa-supplicant`, `iw` and
  `wireless-tools`, which live in Termux's root repository.
- `doctor --fix` uses the absolute `$PREFIX/bin/pkg` path, so it also works
  from `wifiatk root` where root's PATH lacks Termux binaries.
- Missing tools are installed in one `pkg install` command, with a
  one-by-one fallback and a final re-check.
- The doctor menu applies fixes by default and shows the result immediately.

### Changed

- The main menu is shorter: 9 items instead of 12.
- Interactive attack modes are PIN, PBC and Auto. Pixie Dust is no longer
  offered in the menu or web UI because the native backend cannot run it.
- Auto mode now scans WPS networks and tries them from the native backend.
- The attack options prompt only asks for the HTML report.
- Settings includes the WPA control-socket path.
- 58 unit tests.

## v2.0.0 - 2026-12-07

### Changed

- Removed the vendored WiFuX engine and the Python 3.14 requirement.
- Added a native `wpa_supplicant` backend: real `wps_pin` and `wps_pbc`.
- The attack menu now lists only WPS-enabled networks.
- Pixie Dust now reports that it needs monitor mode and reaver instead of
  running an endless fake loop.
- Reports and `cracked.json` are written by WifiATK itself.
- Doctor checks `wpa_cli`, `wpa_supplicant` and the control socket.
- 55 unit tests.

## v1.0.5 - 2026-12-07

### Fixed

- A saved `p2p0` interface is ignored when `wlan0` / `wlan*` is available.
  Explicit `--iface` still overrides the choice.

### Tests

- 50 unit tests.

## v1.0.4 - 2026-12-07

### Fixed

- Interface selection now prefers `wlan0` / `wlan*` over `p2p0`. Android
  exposes `p2p0` next to the real WiFi interface, and scanning `p2p0` misses
  WPS information.
- `doctor` and the web dashboard use the same interface preference.
- A scan with zero networks now says so; a scan with networks but no WPS says
  how many networks were found and suggests enabling WPS.
- `wifiatk scan --debug` saves the raw `iw` / `iwlist` output for diagnosis.

### Tests

- 48 unit tests.

## v1.0.3 - 2026-12-07

### Fixed

- `doctor --fix` runs a full `pkg upgrade -y` when `pkg install python` still
  leaves Python older than 3.14. This handles stale Termux dependency sets.
- The fix logs the repo's `pkg show python` version, so a stale mirror is
  visible instead of silent.
- `installer.sh` uses the same full-upgrade fallback.

### Tests

- 45 unit tests.

## v1.0.2 - 2026-12-07

### Fixed

- `doctor --fix` and `installer.sh` now upgrade Termux's `python` package to
  3.14 with `pkg`. uv's managed Python builds are not available for Android,
  so `uv python install 3.14` is only a last-resort fallback.
- Missing tools are installed one package at a time. One unavailable package
  no longer blocks `util-linux` or the other tools.
- `reaver` and `wash` are no longer required. They are not in the Termux
  repositories, and the WiFuX engine implements WPS in Python.
- Python 3.14 hints now use `pkg upgrade -y && pkg install python`.

### Tests

- 44 unit tests, including the Termux `pkg` Python upgrade path and the
  unavailable-package case.

## v1.0.1 - 2026-12-07

### Fixed

- `wifiatk doctor` no longer crashes on Android when `/proc/net/dev` is not
  readable. Interface discovery now tolerates `PermissionError` and other
  `OSError`s from sysfs and `/proc`.
- `wifiatk root` now resolves the terms and ownership prompts **before**
  escalating. Some `su` builds do not forward stdin to the child, which made
  the child decline the terms even after the user typed `OWN`.
- `wifiatk root` prefers `sudo` (when installed) over raw `su`, because
  `sudo` preserves the terminal and environment more reliably.
- `installer.sh` installs Python 3.14 with `uv` automatically when Termux's
  `python3` is older. `wifiatk doctor --fix` does the same and re-runs the
  checks afterwards.
- `--dry-run` probes the real engine interpreter, and interface discovery
  falls back to `wlan0` when Android restricts sysfs.
- Root hints now point to `wifiatk root` instead of the fragile
  `su -c 'wifiatk ...'`.

### Tests

- 42 unit tests, including restricted-`/proc` and pre-escalation root tests.

## v1.0.0 - 2026-12-07

### Added

- `wifiatk` command with a guided menu, plain-language mode choices and a
  dry-run preview.
- Bilingual UI (Finnish / English) with automatic locale detection and a
  language toggle in the web dashboard.
- `wifiatk scan` with an `iw` parser, `iwlist` fallback and JSON output.
- `wifiatk attack` for Pixie Dust, bruteforce, PBC and auto sweep.
- `wifiatk auto` with signal floor and auto timeouts.
- `wifiatk doctor` environment checks and safe fixes.
- `wifiatk sessions`, `wifiatk resume`, `wifiatk reports` and
  `wifiatk reports --cracked` for WiFuX data.
- Localhost web dashboard with token auth, CSP, Server-Sent Events and
  responsive layout.
- Demo mode (`--demo`) for the CLI, scan and dashboard without root.
- Authorization guard: terms acceptance, ownership confirmation and
  non-interactive `--authorized` / `--yes` requirements.
- Automatic Python discovery for the WiFuX engine, including uv-managed
  Python 3.14.
- `install.sh`, `installer.sh`, `uninstall.sh` and bash completion.
- Built-in help (`wifiatk help`) and long-form `HELP.md`.
- Unit tests (37) and a Playwright E2E test with screenshots.

### Notes

- The vendored WiFuX v2.0 engine requires Python 3.14.
- WifiATK is an independent front-end, not an official WiFuX release.
