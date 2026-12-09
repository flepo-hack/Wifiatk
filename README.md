# WifiATK

**WPS-auditointi Termuxissa - selkeämmin ja turvallisemmin.**
A friendly Termux WPS audit console with a native `wpa_supplicant` backend.

[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Termux%20%2F%20Android-green)](https://termux.dev)
[![License](https://img.shields.io/badge/license-MIT-brightgreen)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.4.0-orange)](CHANGELOG.md)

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
pkg install -y git python iw wireless-tools wpa-supplicant pixiewps
git clone https://github.com/flepo-hack/Wifiatk
cd Wifiatk
bash install.sh
```

### Pika-aloitus

```bash
wifiatk doctor          # tarkista root, työkalut ja WPS-tausta
wifiatk doctor --fix    # asenna puuttuvat
wifiatk                 # interaktiivinen valikko
wifiatk methods         # mitkä hyökkäykset toimivat tällä laitteella
wifiatk audit           # WPS-audit: Pixie Dust + PIN
wifiatk scan --debug    # tallenna raaka iw/iwlist-tuloste
wifiatk web --demo      # esikatsele dashboard ilman rootia
```

### Hyökkäystavat

1. **PIN-yritys (natiivi)** - kokeilee oletus-PINejä ja BSSID-pohjaisia
   PINejä `wps_pin`-komennolla. Tämä on oikea online-yritys. `--null-pin`
   kokeilee ensin tyhjää PINiä.
2. **PBC / painonappi** - lähettää `wps_pbc`-komennon. Paina reitittimen
   WPS-painiketta, kun WifiATK pyytää.
3. **Pixie Dust (natiivi)** - lukee WPS-kättelyn `wpa_supplicant`in
   debug-lokista ja ratkaisee PINin `pixiewps`illä. Ei vaadi monitor-tilaa
   eikä `reaver`ia.
4. **Auto** - kokeilee oletus-PINejä kaikkiin löytyneisiin WPS-verkkoihin.
5. **Audit** - järjestää WPS-verkot (lukitsemattomat, WPS 1.0, tunnetut
   piirisarjat ensin) ja kokeilee Pixie Dustia ja sen jälkeen PINiä.

`--force-wps` yrittää WPS-komentoja myös verkoille, joiden beaconissa ei näy
WPS-lippua. Tämä auttaa vain, jos WPS on oikeasti päällä mutta piilotettu.
Jos WPS on kokonaan pois päältä, WPS-hyökkäystä ei ole olemassa.

`reaver` ja `bully` vaativat monitor-tilan ja pakettien injektoinnin. Androidin
sisäinen Wi-Fi ei yleensä tue sitä, joten ne eivät toimi `wlan0`:lla. Siksi
WifiATK käyttää natiivia Pixie Dustia. Tarkista adapteri:

```bash
wifiatk adapters
```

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
- **Skannaus ei löydä mitään**: Android 11+ tallentaa skannauksen
  `cmd wifi` -palveluun. Kokeile:
  `su -c 'cmd wifi start-scan; cmd wifi list-scan-results'`.
  WifiATK käyttää tätä automaattisesti. Jos ei toimi, asenna
  Termux:API-sovellus ja `pkg install termux-api`, anna sijaintilupa ja
  kokeile `termux-wifi-scaninfo`.
- **Väärä liittymä**: Android näyttää usein `p2p0`-liittymän. WifiATK
  valitsee `wlan0`:n, mutta voit pakottaa sen:
  `wifiatk config --iface wlan0`.
- **WPS-tausta ei valmis**: `wifiatk doctor --fix` asentaa automaattisesti
  `root-repo`n ja puuttuvat paketit. Voit myös ajaa
  `pkg install wpa-supplicant`.
- **wpa_cli ei löydä socketia**: `wifiatk config --wpa-ctrl /polku/sockets`.
- **reaver ei toimi**: sisäinen `wlan0` ei tue monitor-tilaa. Aja
  `wifiatk adapters`. Jos Monitor = no, käytä natiivia Pixie Dustia tai
  USB-adapteria, joka tukee monitor-tilaa ja injektiota.
- **Pixie Dust ei löydä PINiä**: asenna `pixiewps` (`pkg install pixiewps`)
  ja varmista, että kohde on WPS-verkko. Kaikki reitittimet eivät ole
  Pixie-vulnerable.

Täysi opas: [`HELP.md`](HELP.md) ja `wifiatk help`.
Reaverin rajoitukset: [`docs/REAVER.md`](docs/REAVER.md).
Kaikki hyökkäystavat ja niiden vaatimukset: [`docs/METHODS.md`](docs/METHODS.md).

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
| No native Pixie Dust | Native Pixie Dust via `wpa_supplicant` + `pixiewps` |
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
- `pixiewps` for native Pixie Dust (`pkg install pixiewps`)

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
pkg install -y git python iw wireless-tools wpa-supplicant pixiewps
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
   `wps_pin`. This is a real online attempt. `--null-pin` tests the empty PIN
   first.
2. **PBC / push button** - sends `wps_pbc`. Press the router's WPS button
   when prompted.
3. **Pixie Dust (native)** - reads the WPS exchange from `wpa_supplicant`
   debug output and recovers the PIN with `pixiewps`. No monitor mode and no
   `reaver`.
4. **Auto** - tries default PINs on every WPS network found.
5. **Audit** - ranks unlocked WPS targets and tries Pixie Dust, then PIN.

`--force-wps` tries WPS commands even when the beacon does not show the WPS
flag. This only helps with hidden WPS. If WPS is truly disabled, there is no
WPS attack.

`reaver` and `bully` need monitor mode and packet injection. Android's
internal Wi-Fi normally cannot do that, so they do not work on `wlan0`.
WifiATK uses native Pixie Dust instead. Check the adapter:

```bash
wifiatk adapters
```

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
wifiatk adapters        # interfaces + monitor-mode support
wifiatk methods         # what works on internal Wi-Fi vs USB adapter
wifiatk audit           # rank WPS targets, Pixie Dust then PIN
wifiatk audit --force-wps  # also try APs that hide the WPS flag
wifiatk doctor          # environment check
wifiatk doctor --fix    # install missing pieces
wifiatk web             # web dashboard
wifiatk engine          # WPS backend status
wifiatk config          # settings
wifiatk update          # update
wifiatk root            # run as root
```

### Limitations

- The native backend uses `wpa_supplicant`, not monitor mode. Native Pixie
  Dust needs `pixiewps`; `reaver`/`bully` need a monitor-mode adapter.
- PIN attempts can trigger WPS lockout. The app stops on obvious "not
  supported" errors, but it cannot defeat a lockout.
- Real hardware testing is required for each device and router. The project
  includes unit tests and browser E2E tests, not a guarantee that a specific
  router will accept a PIN or PBC.
