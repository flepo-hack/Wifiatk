# Testing

WifiATK has three test layers: unit tests, HTTP API tests and a Playwright
browser test. Hardware-specific behavior is a manual checklist because CI has
no radio and no root.

## Unit tests

```bash
cd /workspace/project/Wifiatk
python3 -m unittest discover -s tests -v
```

Expected: `Ran 44 tests ... OK`.

Coverage:

- `tests/test_i18n.py`: every string exists in Finnish and English, formatting
  and locale detection.
- `tests/test_config.py`: defaults, roundtrip, corrupt JSON, terms, directories.
- `tests/test_scan_parser.py`: `iw` and `iwlist` parsing, frequency helpers,
  BSSID validation, demo data.
- `tests/test_engine.py`: argument builder for every mode, quoting, fake engine
  probe, engine directory discovery.
- `tests/test_guard.py`: ownership confirmation, terms state.
- `tests/test_web.py`: token auth, status, scan, confirmation rejection, demo
  job, terms endpoint, config endpoint.
- `tests/test_cli.py`: version, demo scan JSON, dry-run, non-interactive guard,
  config, help list, doctor JSON.

The tests use `WIFIATK_HOME` in a temporary directory and never touch the real
user config, reports or logs.

## Browser E2E

Prerequisites:

```bash
cd tools
npm install
npx playwright install chromium
```

Run:

```bash
cd tools
node e2e_playwright.mjs
```

Expected output:

```
[e2e] server: http://127.0.0.1:.../?token=e2etoken
[e2e] status pill is DEMO
[e2e] scan rows: 6
[e2e] target: Koti_5G
[e2e] demo attack finished with CRACKED output
[e2e] Finnish UI applied
[e2e] help dialog loaded
[e2e] E2E OK
```

The script:

1. Starts `python3 -m wifiatk web --demo --port 0`.
2. Reads the real URL from stdout.
3. Opens the dashboard in headless Chromium.
4. Waits for the DEMO status.
5. Clicks Scan and checks the table.
6. Selects `Koti_5G`.
7. Types `OWN` and runs the demo attack.
8. Waits for the `done` badge and checks for `CRACKED`.
9. Writes `screenshots/wifiatk-dashboard.png` and
   `screenshots/wifiatk-attack.png`.
10. Switches to Finnish and checks the scan heading.
11. Opens the help dialog and checks the content.
12. Writes `screenshots/wifiatk-finnish.png`.

Demo speed is controlled by `WIFIATK_DEMO_SPEED` (default `0.18` seconds per
line; the E2E uses `0.02`).

## Manual hardware checklist

Run these on a rooted Android device with Termux:

- [ ] `su -c id` returns `uid=0`.
- [ ] `wifiatk doctor` shows root, `su`, engine and Python 3.14 as OK.
- [ ] `wifiatk doctor` does not crash when `/proc/net/dev` is restricted.
- [ ] `wifiatk root` accepts the terms before asking for root.
- [ ] `wifiatk scan` lists real networks with WPS tags.
- [ ] `wifiatk attack --bssid <own router> --mode pixie --dry-run` prints the
      exact command.
- [ ] A real Pixie Dust run on your own router finishes and writes a report.
- [ ] `wifiatk reports` finds the report.
- [ ] `wifiatk reports --cracked` shows the entry.
- [ ] `wifiatk sessions` lists a bruteforce session (if one was created).
- [ ] `wifiatk web` opens on the phone browser and the token is required.
- [ ] Language toggle changes the UI and survives a reload.
- [ ] The ownership confirmation rejects a wrong SSID.
- [ ] `wifiatk doctor --fix` creates missing directories and upgrades Python to 3.14 with `pkg`.

Record the device model, Android version, Termux version, engine version and
the exact command used. Do not paste real credentials into an issue.

## CI notes

- The unit tests need only Python 3.8+.
- The E2E test needs Node 18+ and Chromium.
- No test requires root, a wireless interface or real credentials.
- The vendored engine probe is skipped in demo tests; `test_probe_fake_engine`
  uses a fake `main.py`.
