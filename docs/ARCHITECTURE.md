# Architecture

WifiATK is a Python CLI and a small localhost web app. It has no vendored
attack engine.

## Layers

```text
wifiatk/cli.py        command line, menu, guided flow
wifiatk/wps.py        native WPS backend (wpa_cli wps_pin / wps_pbc)
wifiatk/pixie.py      native Pixie Dust (wpa_supplicant debug + pixiewps)
wifiatk/system.py     iw/iwlist scan parsing, interface/monitor detection, root helpers
wifiatk/doctor.py     environment checks and package installation
wifiatk/web.py        localhost dashboard and JSON API
wifiatk/web/          static dashboard assets
wifiatk/reports.py    report discovery and cracked results
wifiatk/guard.py      terms and ownership confirmation
```

## Attack path

1. `scan_networks()` parses `iw` or `iwlist` output into `Network` objects.
2. The menu filters to networks where `Network.wps` is true.
3. `wps.run_attack()` selects PIN candidates or PBC.
4. `wps.try_pin()` sends `wpa_cli wps_pin <bssid> <pin>` and polls
   `wpa_cli status` until `wpa_state=COMPLETED` or a timeout.
5. On success, `wps.save_result()` writes JSON/HTML/CSV/TXT and appends to
   `cracked.json`.
6. `reports.load_cracked()` reads `cracked.json` for `wifiatk reports --cracked`.

## Backend discovery

`wps.find_ctrl_dir()` checks common Android control-socket directories. If
none works, `wps.ensure_backend()` starts a private `wpa_supplicant` with a
generated config under `~/.local/share/wifiatk/wpa/`.

## No WiFuX

`vendor/wifux/` and `wifiatk/engine.py` were removed. Pixie Dust is
implemented natively in `pixie.py`: a private `wpa_supplicant` performs the
WPS exchange, its debug log supplies the M1/M3 values, and `pixiewps` runs
offline. No monitor mode is needed. `reaver`/`bully` are only relevant for
a USB adapter that supports monitor mode and injection.
