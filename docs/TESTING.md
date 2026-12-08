# Testing

## Unit tests

```bash
python3 -m unittest discover -s tests -v
```

The suite covers:

- scan parsing (`iw` and `iwlist`),
- interface selection (`wlan0` over `p2p0`),
- WPS PIN checksum and candidate generation,
- native `wps_pin`/`wps_pbc` command flow with fake `wpa_cli` output,
- native Pixie Dust debug parsing and `pixiewps` flow,
- attack-method matrix and monitor/tool detection,
- `audit` ranking and NULL-PIN order,
- report and `cracked.json` writing,
- terms and ownership guardrails,
- doctor fixes and JSON output,
- CLI dry-run/demo behavior,
- web API demo jobs.

## Static checks

```bash
uvx ruff check .
bash -n install.sh
bash -n installer.sh
node --check wifiatk/web/app.js
git diff --check
```

## Browser E2E

```bash
cd tools
node e2e_playwright.mjs
```

The E2E starts the dashboard in demo mode and checks the status pill, scan
rows, target selection, demo attack, Finnish UI, and help dialog.

## Hardware

Unit tests use simulated `wpa_cli` output. Real WPS behavior depends on the
device, driver, `wpa_supplicant` build, router WPS implementation and
lockout policy. Test on hardware you own before claiming a router is
vulnerable.
