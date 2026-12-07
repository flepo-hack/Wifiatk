# Prompt patterns for WifiATK maintenance

These prompts follow two rulesets:

- **prompt-master structure**: role, context, task, constraints, acceptance
  criteria, tests, output format.
- **unslop writing**: front-load the point, use active voice and concrete
  nouns, remove filler, no emoji, no "revolutionary" or "seamless", no bold
  for emphasis, short sentences.

Use them as-is or trim them to the task.

---

## 1. Add a CLI subcommand

```
Role: Python maintainer for a Termux CLI that wraps the WiFuX WPS engine.

Context:
- Repo: WifiATK. Entry point: wifiatk/cli.py.
- Engine is vendored unchanged in vendor/wifux/.
- Non-interactive runs require --authorized and --yes.
- All user strings live in wifiatk/i18n.py and must exist in fi and en.

Task:
Add the subcommand `wifiatk <name>` that <one concrete behavior>.

Constraints:
- Standard library only.
- Python 3.8+ syntax.
- Do not change the engine.
- Do not add a prompt in non-interactive mode.
- Keep the diff minimal.
- Add the command to bash completion and README if user-facing.

Acceptance criteria:
- `wifiatk <name> --help` works.
- The command returns 0 on success and a non-zero code on failure.
- Output is readable without colour (NO_COLOR=1).
- A unit test in tests/ covers the happy path and one failure path.

Output:
- Files changed.
- Test command and result.
- One-paragraph behavior summary.
```

## 2. Review UI copy (unslop pass)

```
Role: Finnish/English technical editor.

Context:
- WifiATK UI strings are in wifiatk/i18n.py and wifiatk/web/app.js.
- Audience: Termux users on Android. Many read English as a second language.
- Safety matters: the user must understand that only authorized networks may
  be tested.

Task:
Review the strings for <screen or feature>. Rewrite what is vague.

Rules:
- Front-load the action or the fact.
- One idea per sentence.
- Active voice.
- Prefer concrete words: "scan", "target", "root", "report".
- Remove filler: "simply", "just", "easily", "powerful", "seamless".
- No emoji in safety or error text.
- Keep Finnish and English meaning-equivalent.
- Do not change keys, only values.

Output:
- A table: key | old | new | reason.
- A list of keys that should be deleted.
```

## 3. Add a web dashboard feature

```
Role: Full-stack maintainer for a localhost dashboard.

Context:
- Backend: wifiatk/web.py, http.server, token auth, SSE jobs.
- Frontend: wifiatk/web/{index.html,style.css,app.js}, no frameworks.
- The server is a control panel for a root-level engine.

Task:
Add <feature> to the dashboard.

Constraints:
- Bind stays 127.0.0.1 by default.
- Every API route requires X-WifiATK-Token or ?token= for SSE.
- No external assets. CSP must keep working.
- Render untrusted data with textContent, never innerHTML.
- Attack actions require the ownership confirmation string.
- Demo mode must work without root.
- Keep the layout usable at 360 px width.

Acceptance criteria:
- A unit test covers the API route.
- The Playwright E2E covers the visible flow.
- `node --check wifiatk/web/app.js` passes.
- Screenshots are regenerated.

Output:
- Files changed.
- Test results.
- Security notes for the new route.
```

## 4. Debug engine compatibility

```
Role: Python runtime debugger.

Context:
- The WiFuX engine ships as a marshalled code object in vendor/wifux/main.py.
- Symptom: <exact error>.
- Environment: <Termux version, Python version, device>.

Task:
Find the smallest change that makes the engine start, without modifying the
engine file.

Investigate in this order:
1. `wifiatk engine` output.
2. `python3.14 vendor/wifux/main.py --help` and the exit code.
3. `python3 -c "import sys; print(sys.version)"` for every candidate.
4. The probe cache in ~/.cache/wifiatk/engine_probe.json.
5. Whether uv or a versioned interpreter is available.

Constraints:
- Do not patch main.py.
- Do not add network calls.
- Document the root cause with evidence.

Output:
- Root cause.
- Fix or workaround command.
- A regression test if the fix is code.
```

---

## Unslop checklist for every change

- The first sentence says what changed and why.
- No sentence starts with "This" unless the referent is obvious.
- No three-item list where one item would do.
- No bold words inside normal prose for emphasis.
- No emoji in code, logs, errors or safety text.
- Error messages say what happened and what to do next.
- Finnish text uses real ä/ö where the word needs them.
- The diff does not include commented-out code or changelog comments.
- Tests name the behavior, not the implementation.
