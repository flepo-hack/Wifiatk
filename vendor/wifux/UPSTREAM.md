# WiFuX upstream

This directory contains the WiFuX v2.0 engine exactly as provided in the
`WiFuX-main.zip` source archive.

- Project: WiFuX - WPS Security Auditing Tool for Android / Termux
- Author: MD Sakibur Rahman (MSR)
- Upstream: https://github.com/msrofficial/WiFuX
- License: MIT (as stated by the upstream project)
- Engine entry point: `main.py`
- Legacy entry point: `w1.py`

## Why it is vendored

WifiATK is a user-interface layer. It does not reimplement WPS attacks. The
`wifiatk` command discovers this directory, builds a WiFuX command line, and
streams the engine output to the terminal or the local dashboard.

## Python compatibility

The `main.py` engine ships as a marshalled code object. It loads with
**Python 3.14**; older interpreters fail with `bad marshal data`. WifiATK
probes available interpreters and picks a compatible one. See
`wifiatk doctor` and `wifiatk engine`.

## Modifications

None. WifiATK does not patch the engine. The wrapper lives in the repository
root and in `wifiatk/`.
