# Prompt patterns for WifiATK maintenance

These prompts follow two rulesets:

- **prompt-master structure**: role, context, task, constraints, acceptance
  criteria, tests, output format.
- **unslop writing**: front-load the point, use active voice and concrete
  nouns, remove filler, no emoji, no "revolutionary" or "seamless", no bold
  for emphasis, short sentences.

---

## 1. Add a CLI subcommand

```
Role: Python maintainer for a Termux WPS audit CLI.

Context:
- Repo: WifiATK. Entry point: wifiatk/cli.py.
- Native backend: wifiatk/wps.py uses wpa_cli wps_pin and wps_pbc.
- No vendored engine.
- Non-interactive runs require --authorized and --yes.
- All user strings live in wifiatk/i18n.py and must exist in fi and en.

Task:
Add the subcommand `wifiatk <name>` that <one concrete behavior>.

Constraints:
- Standard library only.
- Python 3.8+ syntax.
- Do not add a fake attack path.
- Do not add a prompt in non-interactive mode.
- Keep the diff minimal.
- Add the command to bash completion and README if user-facing.

Acceptance criteria:
- `wifiatk <name> --help` works.
- The command returns 0 on success and a non-zero code on failure.
- Output is readable without colour (NO_COLOR=1).
- Tests cover success and failure.
```

## 2. Add a WPS PIN generator

```
Role: Python maintainer for WifiATK.

Context:
- PIN checksum and candidates live in wifiatk/wps.py.
- A WPS PIN is 8 digits; the last digit is a checksum.
- The checksum weights odd digits by 3 and even digits by 1.

Task:
Add <algorithm> and return only checksum-valid PINs.

Constraints:
- Keep pin_candidates() deterministic and bounded.
- Deduplicate results.
- Do not remove the default PINs.
- Add unit tests for known PINs.

Acceptance criteria:
- `wifiatk.wps.wps_checksum("1234567") == 0`.
- Every returned PIN passes the checksum.
- Tests pass with `python3 -m unittest discover -s tests`.
```

## 3. Debug the native backend

```
Role: Python and Termux debugger.

Context:
- Symptom: <exact error>.
- Device: <Android version, WiFi chip, wpa_supplicant version>.
- Interface: <wlan0 or p2p0>.
- Output of `wifiatk doctor --json`.

Task:
Find the smallest change that makes a real wps_pin or wps_pbc attempt work.

Investigate in this order:
1. `wifiatk doctor` and `wifiatk engine`.
2. `iw dev` to confirm wlan0 exists.
3. `wpa_cli -i wlan0 status` for the control socket.
4. `wifiatk scan --iface wlan0 --debug` for WPS information.
5. `wifiatk config --wpa-ctrl <socket dir>` if the socket is elsewhere.

Constraints:
- Do not fake progress.
- Do not claim a router is vulnerable without a real success.
- Do not bypass WPS lockouts.
- Keep credentials out of logs.

Acceptance criteria:
- The error message names the failing command or socket.
- A unit test covers the failure path.
- The user can reproduce the result with the printed command.
```
