# WifiATK

**WPS-auditointi Termuxissa - selkeämmin ja turvallisemmin.**
A friendly Termux WPS audit console with a native `wpa_supplicant` backend.

[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Termux%20%2F%20Android-green)](https://termux.dev)
[![License](https://img.shields.io/badge/license-MIT-brightgreen)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.0.1-orange)](CHANGELOG.md)

![WifiATK dashboard](screenshots/wifiatk-dashboard.png)

> **Authorized use only.** Use WifiATK only on networks you own or have
> written permission to test. Unauthorized access is a crime.

---

## Suomeksi

WifiATK on Termuxissa toimiva WPS-auditointikonsoli. Se skannaa verkot,
suodattaa WPS-verkot ja tekee oikeita WPS-yrityksiä `wpa_supplicantin`
kautta. **WiFuX-moottoria ei enää käytetä.**

### Miksi WifiATK

- **Vain WPS-kohteet**: hyökkäysvalikko piilottaa verkot, joissa ei ole WPS:ää.
- **Oikea natiivi tausta**: `wpa_cli wps_pin` ja `wpa_cli wps_pbc`.
- **Ei Python 3.14 -vaatimusta**: Python 3.8+ riittää.
- **Suomi/englanti** käyttöliittymä ja sisäänrakennettu opas (`wifiatk help`).
- **Älykäs ympäristön tarkistus** (`wifiatk doctor`): root, `su`, `iw`,
  `wpa_supplicant`, `wpa_cli`, rfkill ja liittymä.
- **Paikallinen web-dashboard** (`wifiatk web`): skannaus, kohdevalinta,
  reaaliaikainen loki ja raportit. Vain localhost, token-suojattu.
- **Turvaportit**: käyttöehdot, kohdeverkon omistajuuden vahvistus ja
  `--dry-run`-esikatselu.
- **Raportit** löytyvät automaattisesti (`wifiatk reports`).
- **Demo-tila** ilman rootia: `wifiatk scan --demo`, `wifiatk web --demo`.

### Pika-asennus

```bash
curl -sLo installer.sh https://raw.githubusercontent.com/flepo-hack/Wifiatk/main/installer.sh && bash installer.sh
```

Manuaalinen:

```bash
pkg update && pkg upgrade -y
pkg install -y root-repo
pkg update -y
pkg install -y git python iw wireless-tools wpa-supplicant
git clone https://github.com/flepo-hack/Wifiatk
cd Wifiatk
bash install.sh
```

### Pika-aloitus

```bash
wifiatk doctor          # tarkista root, työkalut ja WPS-tausta
wifiatk doctor --fix    # asenna puuttuvat
wifiatk                 # interaktiivinen valikko
wifiatk scan --debug    # tallenna raaka iw/iwlist-tuloste
wifiatk web --demo      # esikatsele dashboard ilman rootia
```

### Hyökkäystavat

1. **PIN-yritys (natiivi)** - kokeilee oletus-PINejä ja BSSID-pohjaisia
   PINejä `wps_pin`-komennolla. Tämä on oikea online-yritys.
2. **PBC / painonappi** - lähettää `wps_pbc`-komennon. Paina reitittimen
   WPS-painiketta, kun WifiATK pyytää.
3. **Auto** - kokeilee oletus-PINejä kaikkiin löytyneisiin WPS-verkkoihin.

Pixie Dust ei ole valikossa. Se vaatii monitor-tilan ja `reaver`in, jota
natiivi `wpa_supplicant`-tausta ei tue. WifiATK ei teeskentele sitä.

WPS-lukitus: jos reititin lukittuu, odota tai käynnistä se uudelleen. Älä
yritä ohittaa lukkoa.

### Raportit

```bash
wifiatk reports
wifiatk reports --cracked
```

Tulokset tallentuvat:

```text
~/.local/share/wifiatk/reports/
  wifiatk-*.json
  wifiatk-*.html
  cracked.json
```

### Vianmääritys

- **Ei WPS-verkkoja**: tarkista, että WPS on päällä reitittimessä. Aja
  `wifiatk scan --iface wlan0 --debug` ja katso
  `~/.local/share/wifiatk/logs/scan-*.txt`.
- **Väärä liittymä**: Android näyttää usein `p2p0`-liittymän. WifiATK
  valitsee `wlan0`:n, mutta voit pakottaa sen:
  `wifiatk config --iface wlan0`.
- **WPS-tausta ei valmis**: `wifiatk doctor --fix` asentaa automaattisesti
  `root-repo`n ja puuttuvat paketit. Voit myös ajaa
  `pkg install wpa-supplicant`.
- **wpa_cli ei löydä socketia**: `wifiatk config --wpa-ctrl /polku/sockets`.

Täysi opas: [`HELP.md`](HELP.md) ja `wifiatk help`.

---

## English

WifiATK is a WPS audit console for Termux. It scans networks, filters
WPS-enabled targets, and performs real WPS attempts through
`wpa_supplicant`. It does **not** use the WiFuX engine.

### Why WifiATK

| WiFuX wrapper | WifiATK native |
|---|---|
| Vendored marshal engine | No vendored engine |
| Python 3.14 required | Python 3.8+ |
| All networks selectable | Only WPS networks are selectable |
| Fake/endless progress | Real `wps_pin` / `wps_pbc` commands |
| English-only help | Finnish and English UI + built-in guide |
| Manual setup | `wifiatk doctor` checks root, tools and backend |
| Terminal only | Optional localhost web dashboard with live output |
| No authorization prompt | Terms + ownership confirmation before any run |
| Hard to preview | `--dry-run` prints the exact command |
| Reports scattered | `wifiatk reports` finds them |

### Requirements

- Android device with **root** (Magisk or KernelSU)
- **Termux** from F-Droid (not the Play Store build)
- A Wi-Fi adapter that exposes `wlan0`
- `wpa_supplicant` and `wpa_cli`
- `iw` or `iwlist` for scanning

### Install

**One command (recommended):**

```bash
curl -sLo installer.sh https://raw.githubusercontent.com/flepo-hack/Wifiatk/main/installer.sh && bash installer.sh
```

**Manual:**

```bash
pkg update && pkg upgrade -y
pkg install -y root-repo
pkg update -y
pkg install -y git python iw wireless-tools wpa-supplicant
git clone https://github.com/flepo-hack/Wifiatk
cd Wifiatk
bash install.sh
```

### Quick start

```bash
wifiatk doctor            # environment check
wifiatk doctor --fix      # install missing pieces
wifiatk                   # interactive menu
wifiatk scan --debug      # save raw iw/iwlist output
wifiatk web --demo        # dashboard preview, no root
```

### Attack modes

1. **PIN attempt (native)** - tries default and BSSID-derived PINs with
   `wps_pin`. This is a real online attempt.
2. **PBC / push button** - sends `wps_pbc`. Press the router's WPS button
   when prompted.
3. **Auto** - tries default PINs on every WPS network found.

Pixie Dust is not in the menu. It needs monitor mode and `reaver`, which
the native `wpa_supplicant` backend does not provide. WifiATK does not fake
it.

WPS lockout: if the router locks, wait or power-cycle it. Do not bypass it.

### Commands

```bash
wifiatk                 # menu
wifiatk guided          # guided start
wifiatk scan            # scan networks
wifiatk scan --debug    # save raw scan output
wifiatk attack          # attack one network
wifiatk auto            # try every WPS network
wifiatk reports         # list reports
wifiatk doctor          # environment check
wifiatk doctor --fix    # install missing pieces
wifiatk web             # web dashboard
wifiatk engine          # WPS backend status
wifiatk config          # settings
wifiatk update          # update
wifiatk root            # run as root
```

### Limitations

- The native backend uses `wpa_supplicant`, not monitor mode. Pixie Dust is
  therefore not available here.
- PIN attempts can trigger WPS lockout. The app stops on obvious "not
  supported" errors, but it cannot defeat a lockout.
- Real hardware testing is required for each device and router. The project
  includes unit tests and browser E2E tests, not a guarantee that a specific
  router will accept a PIN or PBC.
