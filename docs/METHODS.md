# Attack methods: what Wifite/WiFuX do and what works on Android

This is the honest method matrix. No tool can crack every modern router.
A modern AP with WPS disabled, a strong WPA2/WPA3 passphrase and PMF enabled
is not broken by Wifite, WiFuX or WifiATK.

## Wifite / Wifite2 / Wifite3 methods

| Method | What it needs | Works on internal Android wlan0? |
|---|---|---|
| WPS Pixie Dust | WPS enabled; WPS exchange; `pixiewps` | **Yes**, with `wpa_supplicant` + `pixiewps` |
| WPS PIN brute force | WPS enabled; online attempts | **Yes**, but slow and can lock the AP |
| WPS NULL PIN | WPS enabled; buggy AP | **Yes** |
| WPS PBC | physical WPS button | **Yes**, if you can press the button |
| PMKID | monitor mode + injection; `hcxdumptool` | No, needs a USB monitor adapter |
| WPA/WPA2 handshake | monitor mode + injection + deauth; `aircrack-ng` | No, needs a USB monitor adapter |
| WPA3/SAE capture | monitor mode + injection; `hcxdumptool`/`hashcat` | No, needs a USB monitor adapter |
| WEP | monitor mode + injection; `aircrack-ng` | No, and WEP is obsolete |
| Evil Twin | monitor mode + `hostapd` + portal | No, needs a USB adapter and extra setup |

Wifite is an orchestrator: it wraps `reaver`, `bully`, `pixiewps`,
`hcxdumptool`, `hcxtools`, `aircrack-ng`, `hashcat` and `tshark`. It does not
implement a new cryptographic attack.

## Why reaver/bully fail on the internal radio

`reaver` and `bully` need raw 802.11 capture and packet injection. Android's
built-in Wi-Fi driver exposes a managed `wlan0`, not a monitor interface.
Root does not add monitor mode. See [REAVER.md](REAVER.md).

## What WifiATK supports now

```bash
wifiatk methods
```

- **Internal wlan0:** WPS Pixie Dust, WPS PIN, WPS NULL PIN, WPS PBC.
- **USB monitor adapter:** the matrix shows PMKID, handshake, WPA3, WEP and
  evil-twin as separate methods. They require external tools that Termux does
  not package by default (`hcxdumptool`, `hcxtools`, `aircrack-ng`,
  `hashcat`, `hostapd`).
- `wifiatk audit` ranks unlocked WPS targets and tries Pixie Dust first, then
  PIN. It skips locked APs instead of hammering them.
- `--force-wps` attempts WPS even when the beacon omits the WPS flag. This
  only helps with hidden WPS, not with WPS that is truly disabled.

## Modern router reality

- Many modern routers ship with WPS off. If WPS is off, there is no WPS attack.
- Some routers lock WPS after a few wrong PINs. WifiATK detects lockout errors
  and stops that target.
- Pixie Dust is not universal. It only works on APs with weak WPS nonces.
  WPS 1.0 is more often vulnerable than WPS 2.0, but version alone is not a
  guarantee.
- WPA2/WPA3 with a long random passphrase cannot be brute-forced in practice.
  PMKID/handshake capture only gives an offline hash; a weak dictionary
  password is still required.
- WPA3/PMF blocks deauthentication-based handshake capture.

## References

- Wifite2 methods and flags: https://github.com/kimocoder/wifite2
- Kali Wifite documentation: https://www.kali.org/tools/wifite/
- WPS Pixie Dust in 2025 firmware: https://3wifi.app/blog/wifi-security/wps-pixie-dust-2025
- NetRise Pixie Dust research summary:
  https://www.helpnetsecurity.com/2025/09/17/many-networking-devices-are-still-vulnerable-to-pixie-dust-attack/
- WPS lock/version target selection:
  https://hackindex.io/platforms/wireless/vulnerability-discovery/detecting-wps-vulnerable-networks

Only test networks you own or have written permission to test.
