# Security policy and safe use

WifiATK wraps a WPS auditing engine. That makes the boundary explicit:

- Use it only on networks you own or have **written permission** to test.
- Unauthorized access to a network is a crime.
- You are responsible for your use.

## Guardrails in WifiATK

| Control | Where | What it does |
|---|---|---|
| Terms acceptance | `guard.py` | Must accept once before an attack |
| Ownership confirmation | `guard.py` | Type the SSID or `OWN` before a run |
| Non-interactive guard | `cli.py` | Automation requires `--authorized` and `--yes` |
| Dry run | `cli.py` | `--dry-run` prints the command without running it |
| Localhost web bind | `web.py` | Server listens on `127.0.0.1` by default |
| API token | `web.py` | Random token required on every API call |
| Remote opt-in | `cli.py` | LAN exposure needs `--allow-remote` |
| Attack confirmation | `web.py` | The web API also requires the ownership string |
| CSP and no CORS | `web.py` | Same-origin only, no framing, no external assets |
| No telemetry | all | WifiATK makes no outbound connections |

WifiATK does **not** bypass root, patch the engine, or add new attack
techniques. The engine is vendored unchanged in `vendor/wifux/`.

## Data handling

- Reports and sessions stay in `~/.WiFuX/`.
- WifiATK logs stay in `~/.local/share/wifiatk/logs/`.
- Config stays in `~/.config/wifiatk/config.json`.
- The web dashboard stores the session token in `sessionStorage` only.
- No analytics, no crash uploads, no remote logging.

## Web dashboard threat model

The dashboard is a local control panel for a root-level engine. Treat the URL
and token like a password.

- Default bind: `127.0.0.1`.
- Do not expose it to an untrusted network.
- If you use `--host 0.0.0.0 --allow-remote`, put it behind a trusted network
  and a firewall. The token is the only authentication.
- The dashboard does not implement TLS. Do not use it over the public internet.
- The API rejects requests without the token and validates the ownership
  confirmation before starting a job.
- The CSP allows only same-origin CSS, JS and SSE.

## Vendored engine

`vendor/wifux/main.py` is an obfuscated, marshalled Python payload from the
upstream WiFuX project. Obfuscated code cannot be reviewed line by line in this
repository. If that is a concern:

1. Review the upstream project and its release history.
2. Run WifiATK in a disposable environment.
3. Use `--dry-run` to inspect the exact engine command before running it.

WifiATK does not modify or re-sign the engine.

## Reporting a problem

Open an issue in the repository without secrets, tokens, passwords or personal
data. For a sensitive report, describe the impact and ask for a private channel
first.

## Scope

In scope:

- command injection in WifiATK's argument construction,
- token bypass or CSRF in the web dashboard,
- path traversal in the static file server,
- accidental remote exposure,
- guardrail bypasses.

Out of scope:

- the upstream engine's attack logic,
- router firmware vulnerabilities,
- legal consequences of unauthorized use.
