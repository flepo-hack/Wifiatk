# Changelog

All notable changes to WifiATK are documented here.

## v1.0.0 - 2026-12-07

### Added

- `wifiatk` command with a guided menu, plain-language mode choices and a
  dry-run preview.
- Bilingual UI (Finnish / English) with automatic locale detection and a
  language toggle in the web dashboard.
- `wifiatk scan` with an `iw` parser, `iwlist` fallback and JSON output.
- `wifiatk attack` for Pixie Dust, bruteforce, PBC and auto sweep.
- `wifiatk auto` with signal floor and auto timeouts.
- `wifiatk doctor` environment checks and safe fixes.
- `wifiatk sessions`, `wifiatk resume`, `wifiatk reports` and
  `wifiatk reports --cracked` for WiFuX data.
- Localhost web dashboard with token auth, CSP, Server-Sent Events and
  responsive layout.
- Demo mode (`--demo`) for the CLI, scan and dashboard without root.
- Authorization guard: terms acceptance, ownership confirmation and
  non-interactive `--authorized` / `--yes` requirements.
- Automatic Python discovery for the WiFuX engine, including uv-managed
  Python 3.14.
- `install.sh`, `installer.sh`, `uninstall.sh` and bash completion.
- Built-in help (`wifiatk help`) and long-form `HELP.md`.
- Unit tests (37) and a Playwright E2E test with screenshots.

### Notes

- The vendored WiFuX v2.0 engine requires Python 3.14.
- WifiATK is an independent front-end, not an official WiFuX release.
