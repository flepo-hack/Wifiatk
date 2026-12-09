# Why reaver does not work on Termux/Android

`reaver` and `bully` are monitor-mode WPS tools. They need an interface that
can capture raw 802.11 frames and inject packets. Android's built-in Wi-Fi
driver normally exposes only a managed `wlan0`; root does not add monitor
mode or packet injection.

Typical failures:

```text
Interface doesn't support scanning
Failed to open 'wlan0mon' for capturing
monitor mode vif enabled ... [not supported]
```

`wifiatk adapters` shows the interface type and whether its phy advertises
monitor mode:

```text
Interface  Type      PHY    Monitor
wlan0      managed   phy0   no
```

If Monitor is `no`, `reaver`, `bully`, `wash`, `airmon-ng` and `wifite`
cannot use that radio. A USB Wi-Fi adapter with monitor mode and packet
injection is required for those tools.

## If scanning finds nothing

Android 11+ exposes the framework scan cache through `cmd wifi`:

```bash
su -c 'cmd wifi start-scan; cmd wifi list-scan-results'
```

WifiATK tries `iw`, `iwlist`, `wpa_cli`, `cmd wifi` and
`termux-wifi-scaninfo` in that order. The Termux:API path needs the
Termux:API app, the `termux-api` package and location permission.

## The replacement used by WifiATK

WifiATK uses the WPS exchange from `wpa_supplicant` instead of raw monitor
mode:

1. Start a private `wpa_supplicant` with WPS debug output (`-K -d -f log`).
2. Send `wps_reg <BSSID> <PIN>` through `wpa_cli`.
3. Read `Enrollee Nonce`, `DH own/peer Public Key`, `AuthKey`, `E-Hash1`
   and `E-Hash2` from the debug log.
4. Run `pixiewps` offline with those values.
5. Use the recovered PIN to finish WPS registration and read the PSK.

This is the same approach as OneShot. It needs `pixiewps` but no monitor
mode:

```bash
pkg install root-repo
pkg update -y
pkg install -y pixiewps wpa-supplicant iw
wifiatk adapters
wifiatk attack --mode pixie --bssid <BSSID> --ssid <SSID>
```

`pixiewps` is available in Termux's root repository. `reaver` and `bully`
are not required and are not bundled.

## Honest limits

- Pixie Dust only works on APs with weak WPS nonces. A modern router may
  return no PIN even when the exchange completes.
- WPS must be enabled on the target AP.
- Some Android vendors block a second supplicant on `wlan0`. If the private
  supplicant cannot start, turn Wi-Fi off in Android settings and retry, or
  use a USB adapter.
- Only test networks you own or have written permission to test.

## References

- OneShot (wpa_supplicant WPS, no monitor mode):
  https://github.com/kimocoder/OneShot
- pixiewps:
  https://github.com/wiire-a/pixiewps
- wpa_supplicant WPS README:
  https://github.com/vanhoefm/hostap-wpa3/blob/master/wpa_supplicant/README-WPS
- Termux root repository (contains `pixiewps`):
  https://packages.termux.dev/apt/termux-root/
