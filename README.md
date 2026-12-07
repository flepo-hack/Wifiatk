# WifiATK

**WPS-auditointi Termuxissa - selkeämmin ja turvallisemmin.**
A friendlier Termux front-end for the [WiFuX](https://github.com/msrofficial/WiFuX) WPS audit engine.

[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Termux%20%2F%20Android-green)](https://termux.dev)
[![License](https://img.shields.io/badge/license-MIT-brightgreen)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.1-orange)](CHANGELOG.md)

![WifiATK dashboard](screenshots/wifiatk-dashboard.png)

> **Authorized use only.** Use WifiATK only on networks you own or have
> written permission to test. Unauthorized access is a crime.

---

## Suomeksi

WifiATK on Termuxissa toimiva käyttöliittymä WiFuX-moottorille. Se tekee
WPS-auditoinnista selkeämpää: skannaa verkot, valitse kohde numerolla,
valitse hyökkäystapa ja aja. Jokainen komento näytetään ennen ajoa.

### Pika-asennus

```bash
curl -sLo installer.sh https://raw.githubusercontent.com/flepo-hack/Wifiatk/main/installer.sh && bash installer.sh
```

### Pika-aloitus

```bash
wifiatk doctor          # tarkista root, työkalut ja moottori
wifiatk                 # interaktiivinen valikko
wifiatk web --demo      # esikatsele dashboard ilman rootia
```

### Tärkeimmät parannukset WiFuXiin verrattuna

- **Ohjattu aloitus**: tarkistus -> skannaus -> kohde -> tila -> vahvistus -> ajo.
- **Suomi/englanti** käyttöliittymä ja sisäänrakennettu opas (`wifiatk help`).
- **Älykäs ympäristön tarkistus** (`wifiatk doctor`): root, `su`, `iw`,
  `wpa_supplicant`, `pixiewps`, rfkill, liittymä ja Python-versio.
- **Automaattinen Python 3.14 -tunnistus** WiFuX-moottorille.
- **Paikallinen web-dashboard** (`wifiatk web`): skannaus, kohdevalinta,
  reaaliaikainen loki ja raportit. Vain localhost, token-suojattu.
- **Turvaportit**: käyttöehdot, kohdeverkon omistajuuden vahvistus ja
  `--dry-run`-esikatselu.
- **Raportit ja istunnot** löytyvät automaattisesti (`wifiatk reports`,
  `wifiatk sessions`).
- **Demo-tila** ilman rootia: `wifiatk scan --demo`, `wifiatk web --demo`.

Täysi opas: [`HELP.md`](HELP.md) ja `wifiatk help`.

---

## English

WifiATK is a usability layer around the WiFuX v2.0 engine. It does not
reimplement WPS attacks. It discovers the vendored engine, builds a safe
command line, runs it, and presents the results.

### Why WifiATK

| WiFuX | WifiATK |
|---|---|
| Long argument list | Guided menu and plain-language choices |
| English-only help | Finnish and English UI + built-in guide |
| Manual environment setup | `wifiatk doctor` checks root, tools, rfkill, interface and Python |
| Terminal only | Optional localhost web dashboard with live output |
| No authorization prompt | Terms + ownership confirmation before any run |
| Hard to preview | `--dry-run` prints the exact engine command |
| Reports scattered | `wifiatk reports` and `wifiatk sessions` find them |

### Requirements

- Android device with **root** (Magisk or KernelSU)
- **Termux** from F-Droid (not the Play Store build)
- A Wi-Fi adapter that exposes `wlan0`
- **Python 3.14** for the vendored WiFuX engine. The WifiATK CLI itself runs
  on Python 3.8+.
- Optional: `iw`, `iwlist`, `wpa_supplicant`, `pixiewps`

### Install

**One command (recommended):**

```bash
curl -sLo installer.sh https://raw.githubusercontent.com/flepo-hack/Wifiatk/main/installer.sh && bash installer.sh
```

**Manual:**

```bash
pkg update && pkg upgrade -y
pkg install root-repo git python iw wireless-tools wpa-supplicant pixiewps -y
git clone https://github.com/flepo-hack/Wifiatk
cd Wifiatk
bash install.sh
```

After installation, `wifiatk` works from any directory. The menu and all
prompts run as your Termux user; WifiATK escalates only the scan or attack
command. `wifiatk root` is optional and runs the whole session as root.

If Python 3.14 is missing, run `wifiatk doctor --fix`. It installs Python
3.14 through `uv` and points WifiATK at it.

### Quick start

```bash
wifiatk doctor            # environment check
wifiatk                   # interactive menu (asks root only when needed)
wifiatk root              # optional: run the whole session as root
wifiatk root scan         # scan through root
wifiatk web --demo        # dashboard preview, no root
```

### Commands

| Command | What it does |
|---|---|
| `wifiatk` | Interactive menu |
| `wifiatk root [command]` | Re-run as root through su/sudo |
| `wifiatk guided` | Guided start: check, scan, pick, attack |
| `wifiatk scan [--json] [--demo]` | Scan nearby WPS networks |
| `wifiatk attack --bssid MAC --mode pixie` | Attack one network |
| `wifiatk auto` | Try every WPS network once |
| `wifiatk sessions` | List saved bruteforce sessions |
| `wifiatk resume --bssid MAC` | Resume a session |
| `wifiatk reports [--cracked] [--open]` | List reports and cracked networks |
| `wifiatk doctor [--fix]` | Check and safely fix the environment |
| `wifiatk help [section]` | Built-in guide |
| `wifiatk web [--demo] [--port N]` | Local web dashboard |
| `wifiatk config [--show]` | Show or change settings |
| `wifiatk engine` | Engine path, Python version and probe result |
| `wifiatk terms [--reset]` | Show or reset terms acceptance |
| `wifiatk update` | Update from git |
| `wifiatk version` / `about` | Version and credits |

Attack modes: `pixie` (fast, start here), `brute` (slow, can lock the router),
`pbc` (push button), `auto` (sweep all WPS networks once).

Useful attack flags:

```bash
--iface wlan0            # interface
--report                 # HTML report on success
--json-out FILE          # JSON result
--csv-out FILE           # CSV result
--log FILE               # engine log
--check-vuln             # vulnerability check first
--signal-analysis        # signal analysis first
--mac-changer            # change MAC per bruteforce attempt
--force                  # Pixie force
--ignore-locks           # ignore WPS locks
--delay N                # delay between PIN attempts
--lock-delay N           # wait after a WPS lock
--max-attempts N         # PIN attempt limit
--m57-timeout N          # M5/M7 response timeout
--auto-signal DBM        # auto sweep signal floor
--authorized             # confirm ownership (automation)
--yes                    # accept terms (automation)
--dry-run                # print the command, do not run
```

### Guided flow

`wifiatk` -> `1`:

1. Accept the terms once.
2. Check root, tools, interface and engine.
3. Scan nearby networks.
4. Pick a target by number.
5. Pick a mode.
6. Confirm that you own the network.
7. Run the engine and show the output.

### Web dashboard

```bash
wifiatk web
```

The command prints a localhost URL with a random token. The dashboard can
scan, select a target, run an attack, stream the output and list reports.
It binds to `127.0.0.1` by default. Exposing it to the LAN requires
`--host 0.0.0.0 --allow-remote` and is not recommended.

Preview without root:

```bash
wifiatk web --demo
```

![WifiATK attack output](screenshots/wifiatk-attack.png)

### How it works

```
wifiatk CLI / web dashboard
        |
        v
wifiatk/engine.py  ->  vendor/wifux/main.py (WiFuX v2.0)
        |
        +--> iw scan parser (system.py)
        +--> reports/sessions reader (reports.py)
        +--> environment checks (doctor.py)
        +--> authorization guard (guard.py)
```

WifiATK never patches the engine. The engine is vendored in
[`vendor/wifux/`](vendor/wifux/UPSTREAM.md).

### Python 3.14 and `bad marshal data`

The WiFuX `main.py` is distributed as a marshalled code object. It loads with
Python 3.14. If `wifiatk engine` reports `bad marshal data`:

```bash
wifiatk doctor --fix
# or manually:
pkg install uv
uv python install 3.14
wifiatk config --python "$(uv python find 3.14)"
wifiatk doctor
```

### Troubleshooting

| Symptom | Fix |
|---|---|
| `Run it as root` | `wifiatk root ...` or `wifiatk doctor --fix` |
| `no superuser binary detected` | Install Magisk/KernelSU, grant Termux root, then `wifiatk doctor --fix` |
| `Unable to up interface` | Check `ip link show`, then `wifiatk config --iface wlan1` |
| `Device or resource busy (-16)` | Toggle WiFi off/on, start the mobile hotspot |
| `wpa_supplicant failed` | `pkill wpa_supplicant`, retry |
| No WPS networks | Disable GPS/Location, toggle WiFi, move closer |
| Router locks | Wait, or use `--lock-delay 120` |
| `bad marshal data` | Install Python 3.14 (see above) |

Logs: `~/.local/share/wifiatk/logs/`

### Development

```bash
python3 -m unittest discover -s tests -v
cd tools && npm install && npx playwright install chromium
cd tools && node e2e_playwright.mjs
```

The E2E test starts a demo server, drives the dashboard with Playwright and
writes screenshots to `screenshots/`.

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md),
[`docs/TESTING.md`](docs/TESTING.md) and [`docs/PROMPTS.md`](docs/PROMPTS.md).

### Safety and legal

- WifiATK is for authorized WPS auditing only.
- Do not test neighbours, companies or public networks without permission.
- Unauthorized access to a network is a crime.
- WifiATK sends no telemetry. Results stay on your device.

Read [`SECURITY.md`](SECURITY.md) before use.

### Credits

- **WiFuX engine**: MD Sakibur Rahman ([msrofficial](https://github.com/msrofficial/WiFuX)), MIT.
- **WifiATK wrapper, UI, docs**: WifiATK contributors, MIT.

WifiATK is an independent project and is not an official WiFuX release.