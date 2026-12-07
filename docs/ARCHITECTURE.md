# Architecture

## Goals

1. Keep the WiFuX engine unchanged.
2. Make the workflow obvious: check, scan, pick, confirm, run.
3. Keep every layer testable without a radio or root.
4. Fail safely: no prompts in non-interactive mode, no attack without
   confirmation.

## Module map

```
wifiatk/
  __main__.py      python -m wifiatk entry point
  cli.py           argparse subcommands + interactive menu
  i18n.py          fi/en strings
  ui.py            colours, tables, prompts, pager
  config.py        XDG paths, JSON config, terms state
  system.py        root helpers, interface discovery, iw/iwlist parsers
  engine.py        engine discovery, Python probe, argument builder, runner
  guard.py         terms + ownership confirmation
  reports.py       WiFuX sessions, reports and cracked networks
  doctor.py        environment checks and safe fixes
  help_content.py  built-in guide sections (fi/en)
  web.py           localhost HTTP API, token auth, SSE jobs
  web/             dashboard HTML, CSS, JS
vendor/wifux/      WiFuX v2.0 engine (unchanged)
tests/             unittest suite
tools/             Playwright E2E and screenshot script
```

## Data flow: CLI attack

```
argparse
  -> Context (config, UI, demo, interactive, yes/dry-run)
  -> guard.ensure_terms
  -> guard.confirm_ownership
  -> engine.find_engine
       -> locate vendor/wifux/main.py
       -> probe candidate interpreters with `main.py --help`
  -> engine.build_args
  -> engine.run_engine
       -> sudo -n / su -c when not root
       -> stream stdout/stderr to terminal + log file
  -> reports hint
```

`wifiatk root` resolves the terms and ownership prompts in the Termux user's
process, then re-execs only the selected command through `sudo -E` or `su -c`.
This keeps stdin and the config path intact on `su` builds that do not forward
stdin to the child.

## Data flow: web attack

```
browser
  -> GET /api/status, /api/scan, /api/reports, /api/help
  -> POST /api/attack {bssid, ssid, mode, confirm, options}
       -> token check
       -> terms check (real mode)
       -> confirmation check
       -> root check (real mode)
       -> job thread
            -> engine.find_engine
            -> engine.build_args
            -> engine.run_engine(on_line=job.add)
  -> GET /api/jobs/<id>/stream (SSE)
       -> replay lines, then `event: done`
```

Demo mode replaces the engine call with `engine.demo_attack_lines`.

## Configuration

Path: `~/.config/wifiatk/config.json`

```json
{
  "version": 1,
  "lang": "fi",
  "iface": "wlan0",
  "engine_path": null,
  "python_cmd": null,
  "accepted_terms": true,
  "accepted_at": "2026-12-07T10:00:00",
  "demo": false
}
```

`WIFIATK_HOME` overrides the home directory. `WIFIATK_CONFIG_DIR`,
`WIFIATK_DATA_DIR` and `WIFIATK_CACHE_DIR` override individual paths. This is
how the tests avoid touching real user data.

## Engine discovery

Order:

1. `--engine` / config `engine_path`
2. `WIFIATK_ENGINE`
3. `vendor/wifux` next to the package
4. `vendor/wifux` in the current directory
5. current directory (if it contains `main.py`)
6. `~/WiFuX`, `~/wifux`
7. `~/.local/share/wifiatk/vendor/wifux`
8. `$PREFIX/share/wifiatk/vendor/wifux`
9. `/data/data/com.termux/files/home/WiFuX`

Python candidates:

1. `--python` / config `python_cmd`
2. `WIFIATK_PYTHON`
3. `python3.14`, `python3.15`
4. uv-managed 3.14/3.15 interpreters
5. `python3.13`, `python3.12`, `python3`, `python`

The probe runs `main.py --help` and caches success by engine mtime and
interpreter path in `~/.cache/wifiatk/engine_probe.json`.

## Security boundaries

- The engine is only started after terms + ownership confirmation.
- `--dry-run` never starts the engine.
- Non-interactive runs require `--authorized` and `--yes`.
- The web server binds to localhost, requires a token, sends a strict CSP, and
  rejects cross-origin use by omission of CORS headers.
- The web API validates the ownership string again, independently of the UI.
- Static file serving is allowlisted to `index.html`, `style.css`, `app.js`.

## Testing strategy

- Pure functions: scan parsers, argument builder, config, i18n, guard.
- HTTP API: `ThreadingHTTPServer` on an ephemeral port with a demo state.
- Browser: Playwright drives the real dashboard, scans, attacks in demo mode,
  switches language and opens help.
- Hardware-specific behavior (root, radio, lock timing) is documented as
  manual-only.
