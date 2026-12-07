# WifiATK manual

This is the long-form manual. The same content is available inside Termux:

```bash
wifiatk help
wifiatk help intro
wifiatk help --list
```

## 1. What WifiATK is

WifiATK is a front-end for the WiFuX v2.0 WPS audit engine. It adds:

- a guided workflow,
- Finnish and English UI text,
- environment checks,
- an `iw` scan parser,
- report and session discovery,
- a localhost web dashboard,
- authorization guardrails.

It does not add new attack techniques. The engine is vendored unchanged in
`vendor/wifux/`.

## 2. Requirements

- Rooted Android device (Magisk or KernelSU)
- Termux from F-Droid
- `wlan0` exposed by the Wi-Fi adapter
- Python 3.14 for the engine (the CLI runs on 3.8+)
- `iw`, `wpa_supplicant`, `pixiewps` (recommended)

Check:

```bash
su -c id
wifiatk doctor
```

WifiATK asks for root only when a scan or attack needs it. You can run the
whole session as root with `wifiatk root`, but it is optional.

If the engine Python is missing, run:

```bash
wifiatk doctor --fix
```

It installs Python 3.14 through `uv` and configures the engine.

## 3. Install and update

```bash
curl -sLo installer.sh https://raw.githubusercontent.com/flepo-hack/Wifiatk/main/installer.sh && bash installer.sh
```

or manually:

```bash
git clone https://github.com/flepo-hack/Wifiatk
cd Wifiatk
bash install.sh
```

Update:

```bash
wifiatk update
```

Uninstall:

```bash
bash uninstall.sh          # keeps config and logs
bash uninstall.sh --purge  # removes config, logs and cache
```

## 4. Find the interface

```bash
ip link show
iw dev
```

WifiATK picks the first wireless interface automatically. Set another one:

```bash
wifiatk config --iface wlan1
```

## 5. Scan

```bash
wifiatk scan
wifiatk scan --json
wifiatk scan --demo
```

The table shows SSID, BSSID, channel, signal, WPS state, lock state,
security and device name. `--json` is suitable for scripts.

Scanning uses `iw`, then `iwlist`. If both are missing:

```bash
pkg install iw wireless-tools
```

## 6. Attack modes

| Mode | Flag | When to use |
|---|---|---|
| Pixie Dust | `-K` | First choice. Fast, works on known-vulnerable routers. |
| Bruteforce | `-B` | Slow. Tries PINs one by one. Can lock the router. |
| PBC | `--pbc` | Requires the router button. Rarely useful. |
| Auto | `--auto` | Tries every WPS network once. Good for an overview. |

Suggested order: scan -> Pixie Dust -> vulnerability check -> bruteforce only
if you own the network and accept the risk.

## 7. Guided flow

```bash
wifiatk
# 1 = guided start
```

The guided flow:

1. Accepts the terms once.
2. Runs `wifiatk doctor`.
3. Scans networks.
4. Asks for a target number.
5. Asks for a mode.
6. Asks for an HTML report and optional checks.
7. Confirms that you own the network.
8. Runs the engine and prints the result.

## 8. Attack options

```bash
wifiatk attack --bssid AA:BB:CC:DD:EE:FF --mode pixie --report
```

| Flag | Meaning |
|---|---|
| `--iface wlan0` | Interface |
| `--report` | HTML report on success |
| `--report-format html\|txt\|csv\|json` | Report format |
| `--detailed-report` | Extra detail in reports |
| `--json-out FILE` | Append JSON result |
| `--csv-out FILE` | Append CSV result |
| `--log FILE` | Engine log |
| `--check-vuln` | Vulnerability check first |
| `--signal-analysis` | Signal analysis first |
| `--mac-changer` | Change MAC per bruteforce attempt |
| `--force` | Pixie force |
| `--ignore-locks` | Ignore WPS lock announcements |
| `--auto-vuln-list` | Add cracked APs to the vulnerability list |
| `--write-legacy` | Also write `stored.txt` / `stored.csv` |
| `--delay N` | Delay between PIN attempts |
| `--lock-delay N` | Wait after a WPS lock |
| `--max-attempts N` | PIN attempt limit (0 = unlimited) |
| `--m57-timeout N` | M5/M7 response timeout |
| `--timeout N` | WPS response timeout |
| `--extra ...` | Extra engine arguments |

Safety and automation:

| Flag | Meaning |
|---|---|
| `--dry-run` | Print the exact command, do not run |
| `--authorized` | Confirm ownership for non-interactive runs |
| `--yes` | Accept the terms for non-interactive runs |
| `--non-interactive` | Never prompt |

Non-interactive runs without `--yes` or `--authorized` fail on purpose.

## 9. Sessions and reports

WiFuX stores data in:

```
~/.WiFuX/sessions/
~/.WiFuX/reports/
```

WifiATK reads it:

```bash
wifiatk sessions
wifiatk resume --bssid AA:BB:CC:DD:EE:FF
wifiatk reports
wifiatk reports --cracked
wifiatk reports --open
```

WifiATK's own logs:

```
~/.local/share/wifiatk/logs/
```

## 10. Web dashboard

```bash
wifiatk web
wifiatk web --demo
wifiatk web --port 9000
```

The server binds to `127.0.0.1`. The printed URL contains a random token.
Every API call needs the token. Do not share the URL.

To expose it to the LAN:

```bash
wifiatk web --host 0.0.0.0 --allow-remote
```

This is not recommended. Use it only on a trusted network.

Dashboard features:

- environment status,
- interface selection,
- scan table with WPS and lock tags,
- target selection,
- mode cards,
- options,
- ownership confirmation,
- live output over Server-Sent Events,
- reports, cracked networks and sessions.

## 11. Doctor

```bash
wifiatk doctor
wifiatk doctor --json
wifiatk doctor --fix
```

Checks:

- Termux
- root / `su` / `sudo`
- WiFuX engine path
- compatible Python
- wireless interfaces
- `iw`, `iwlist`, `wpa_supplicant`, `wpa_cli`, `pixiewps`, `reaver`, `wash`, `rfkill`, `ip`
- rfkill state
- running `wpa_supplicant`
- writable data directories

`--fix` creates missing local directories and can install missing Termux
packages after confirmation. It does not modify system files or bypass root.

## 12. Python 3.14

The engine is a marshalled code object. Python 3.8-3.13 fail with
`bad marshal data`; Python 3.14 works. WifiATK probes interpreters in this
order:

1. `--python` from config
2. `WIFIATK_PYTHON`
3. `python3.14`, `python3.15`
4. uv-managed Python 3.14/3.15
5. `python3.13`, `python3.12`, `python3`, `python`

If none works:

```bash
wifiatk doctor --fix
# or manually:
pkg install uv
uv python install 3.14
wifiatk config --python "$(uv python find 3.14)"
wifiatk engine
```

## 13. Troubleshooting

| Error | Fix |
|---|---|
| `Run it as root` | `wifiatk root ...` |
| `no superuser binary detected` | Install Magisk/KernelSU, grant Termux root, then `wifiatk doctor --fix` |
| `Unable to up interface` | `ip link show`; set the right name with `wifiatk config --iface` |
| `Device or resource busy (-16)` | Toggle WiFi off/on, start the mobile hotspot |
| `wpa_supplicant failed` | `pkill wpa_supplicant`, retry |
| No WPS networks | Disable GPS/Location, toggle WiFi, move closer |
| Router locks | Wait, or `--lock-delay 120` |
| `bad marshal data` | Install Python 3.14 |
| Dashboard does not open | Check the URL and token printed by `wifiatk web` |
| `another attack is already running` | Wait for the current job or restart the server |

## 14. Safety and law

WifiATK is for WPS auditing of networks you own or are authorized to test.

- Do not test neighbours, companies or public networks without permission.
- Do not collect credentials for others.
- Do not use it for denial of service.
- Unauthorized access to a network is a crime.

WifiATK sends no telemetry. Reports stay on your device.

## 15. Command reference

```
wifiatk                         interactive menu
wifiatk root [command]          run as root through su/sudo
wifiatk guided                  guided start
wifiatk scan [--json] [--demo]  scan networks
wifiatk attack --bssid MAC --mode pixie|brute|pbc|auto
wifiatk auto                    automatic sweep
wifiatk sessions                list sessions
wifiatk resume --bssid MAC      resume a session
wifiatk reports [--cracked] [--open]
wifiatk doctor [--fix]          check / fix environment
wifiatk help [section]          help
wifiatk web [--demo] [--port N] web dashboard
wifiatk config [--show]         settings
wifiatk engine                  engine status
wifiatk terms [--reset]         terms
wifiatk update                  update
wifiatk version                 version
wifiatk about                   about
```

## 16. FAQ

**Does WifiATK replace WiFuX?**
No. It is a front-end. The engine is vendored unchanged.

**Does it work without root?**
The UI and demo mode work without root. Scanning and attacks need root.

**Does it send data anywhere?**
No. The web server is local and there is no telemetry.

**Can I use it on Windows?**
The CLI runs on Python 3.8+ anywhere, but scanning and attacks target
Termux/Android with root. The web demo works anywhere.

**Why is the engine's Python 3.14?**
The upstream `main.py` is distributed as a marshalled code object built with
Python 3.14.
