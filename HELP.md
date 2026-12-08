# WifiATK manual

The same content is available inside Termux:

```bash
wifiatk help
wifiatk help intro
wifiatk help --list
```

## 1. What WifiATK is

WifiATK is a WPS audit console for Termux. It adds:

- a guided workflow,
- Finnish and English UI text,
- environment checks,
- an `iw`/`iwlist` scan parser,
- WPS-only target filtering,
- a native `wpa_supplicant` backend (`wps_pin`, `wps_pbc`),
- report discovery,
- a localhost web dashboard,
- authorization guardrails.

It does **not** use the WiFuX engine and does not ship a vendored engine.

## 2. Requirements

- Rooted Android device (Magisk or KernelSU)
- Termux from F-Droid
- `wlan0` exposed by the Wi-Fi adapter
- `wpa_supplicant` and `wpa_cli`
- `iw` or `iwlist` for scanning
- `pixiewps` for native Pixie Dust (`pkg install pixiewps`)

Check:

```bash
su -c id
wifiatk adapters
wifiatk methods
wifiatk audit
wifiatk doctor
wifiatk doctor --fix
```

## 3. Install

```bash
pkg update && pkg upgrade -y
pkg install -y root-repo
pkg update -y
pkg install -y git python iw wireless-tools wpa-supplicant pixiewps
git clone https://github.com/flepo-hack/Wifiatk
cd Wifiatk
bash install.sh
```

## 4. Interface

Android often exposes `wlan0` and `p2p0`. `p2p0` is a P2P interface and is
not suitable for WPS scanning. WifiATK prefers `wlan0`.

```bash
iw dev
wifiatk config --iface wlan0
wifiatk scan --iface wlan0 --debug
```

Raw scan output is saved under `~/.local/share/wifiatk/logs/scan-*.txt`.

## 5. Scan

```bash
wifiatk scan
wifiatk scan --json
```

The attack menu only lists networks that advertise WPS. If a network has no
WPS, WifiATK will not offer it as a target.

## 6. Attack modes

### PIN attempt (native)

Tries default and BSSID-derived WPS PINs with:

```bash
wpa_cli -i wlan0 wps_pin <BSSID> <PIN>
```

This is a real online attempt. Wrong PINs can trigger a router lockout.

### PBC / push button

Sends:

```bash
wpa_cli -i wlan0 wps_pbc <BSSID>
```

Press the router's WPS button when prompted. This is the fastest path when
the router has a physical WPS button.

### Auto

Tries default PINs on every WPS network found.

### Pixie Dust (native)

Reads the WPS M1/M3 exchange from `wpa_supplicant` debug output and runs
`pixiewps` to recover the PIN. No monitor mode, no `reaver`.

```bash
pkg install pixiewps
wifiatk adapters
```

`reaver` and `bully` still need monitor mode and packet injection. Android's
internal Wi-Fi normally cannot do that.

## 7. Reports

```bash
wifiatk reports
wifiatk reports --cracked
```

Results are stored in `~/.local/share/wifiatk/reports/`:

```text
wifiatk-*.json
wifiatk-*.html
cracked.json
```

## 8. Web dashboard

```bash
wifiatk web
wifiatk web --demo
```

The dashboard binds to localhost by default and requires a random token. The
demo mode does not use the radio.

## 9. Troubleshooting

### No WPS networks

- Confirm WPS is enabled on the router.
- Check the interface with `iw dev`.
- Force `wlan0`: `wifiatk scan --iface wlan0 --debug`.
- Inspect the raw file:

```bash
grep -i WPS ~/.local/share/wifiatk/logs/scan-*.txt
```

### WPS backend not ready

```bash
wifiatk doctor --fix
pkg install wpa-supplicant
```

### `wpa_cli` cannot find a control socket

```bash
wifiatk config --wpa-ctrl /path/to/sockets
wifiatk doctor
```

### WPS locked

Wait or power-cycle the router. WifiATK does not bypass lockouts.

## 10. Safety

Use WifiATK only on networks you own or have written permission to test.
Unauthorized access is a crime.
