"""Discovery and execution of the vendored WiFuX engine."""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from . import __version__
from . import config as cfgmod
from .system import is_root, root_command, run

ENGINE_MARKERS = ("main.py", "help.py", "w1.py")
MODES = ("pixie", "brute", "pbc", "auto")


@dataclass
class EngineInfo:
    dir: str = ""
    main: str = ""
    python: str = ""
    python_version: str = ""
    version: str = ""
    ok: bool = False
    error: str = ""
    cached: bool = False

    def as_dict(self):
        return {
            "dir": self.dir,
            "main": self.main,
            "python": self.python,
            "python_version": self.python_version,
            "version": self.version,
            "ok": self.ok,
            "error": self.error,
        }


def _package_root():
    return Path(__file__).resolve().parent.parent


def _candidate_dirs(configured=None):
    candidates = []
    if configured:
        candidates.append(Path(configured).expanduser())
    env_engine = os.environ.get("WIFIATK_ENGINE")
    if env_engine:
        candidates.append(Path(env_engine).expanduser())
    candidates.extend(
        [
            _package_root() / "vendor" / "wifux",
            Path.cwd() / "vendor" / "wifux",
            Path.cwd(),
            Path.home() / "WiFuX",
            Path.home() / "wifux",
            cfgmod.data_dir() / "vendor" / "wifux",
        ]
    )
    prefix = os.environ.get("PREFIX")
    if prefix:
        candidates.append(Path(prefix) / "share" / "wifiatk" / "vendor" / "wifux")
    candidates.append(Path("/data/data/com.termux/files/home/WiFuX"))
    seen = set()
    result = []
    for path in candidates:
        try:
            resolved = str(path.resolve())
        except OSError:
            continue
        if resolved in seen:
            continue
        seen.add(resolved)
        if all((path / marker).exists() for marker in ("main.py",)):
            result.append(path)
    return result


def find_engine_dir(configured=None):
    dirs = _candidate_dirs(configured)
    return str(dirs[0]) if dirs else ""


def _python_candidates(configured=None):
    names = []
    if configured:
        names.append(configured)
    env_python = os.environ.get("WIFIATK_PYTHON")
    if env_python:
        names.append(env_python)
    names.extend(
        [
            "python3.14",
            "python3.15",
            "python3.13",
            "python3.12",
            "python3",
            "python",
        ]
    )
    # uv keeps versioned interpreters outside PATH.
    uv_root = Path.home() / ".local" / "share" / "uv" / "python"
    if uv_root.is_dir():
        for candidate in sorted(uv_root.glob("cpython-3.1[45]*/bin/python3.1[45]"), reverse=True):
            names.append(str(candidate))
    seen = set()
    result = []
    for name in names:
        if not name:
            continue
        found = name if os.path.sep in name else shutil.which(name)
        if found and found not in seen:
            seen.add(found)
            result.append(found)
    return result


def python_version(python):
    result = run([python, "-c", "import sys; print('.'.join(map(str, sys.version_info[:3])))"], timeout=8)
    return result.stdout.strip() if result.ok else ""


def _probe_cache_path():
    return cfgmod.cache_dir() / "engine_probe.json"


def _probe_key(engine_dir, python):
    main = Path(engine_dir) / "main.py"
    try:
        stat = main.stat()
        stamp = "{}-{}".format(int(stat.st_mtime), stat.st_size)
    except OSError:
        stamp = "missing"
    return "{}|{}|{}".format(os.path.realpath(python), os.path.realpath(engine_dir), stamp)


def _load_probe_cache():
    try:
        with _probe_cache_path().open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_probe_cache(cache):
    try:
        cfgmod.cache_dir().mkdir(parents=True, exist_ok=True)
        with _probe_cache_path().open("w", encoding="utf-8") as handle:
            json.dump(cache, handle, indent=2)
    except OSError:
        pass


def probe_engine(engine_dir, python, timeout=12, use_cache=True):
    """Check that *python* can start the engine's ``--help``."""
    key = _probe_key(engine_dir, python)
    if use_cache:
        cached = _load_probe_cache().get(key)
        if cached and cached.get("ok"):
            return EngineInfo(
                dir=engine_dir,
                main=str(Path(engine_dir) / "main.py"),
                python=python,
                python_version=cached.get("python_version", ""),
                version=cached.get("version", ""),
                ok=True,
                cached=True,
            )
    result = run([python, str(Path(engine_dir) / "main.py"), "--help"], timeout=timeout)
    output = (result.stdout or "") + (result.stderr or "")
    ok = result.code == 0 and "WiFuX" in output and "usage:" in output.lower()
    version = ""
    match = re.search(r"v([0-9]+\.[0-9]+(?:\.[0-9]+)?)", output)
    if match:
        version = match.group(1)
    info = EngineInfo(
        dir=engine_dir,
        main=str(Path(engine_dir) / "main.py"),
        python=python,
        python_version=python_version(python),
        version=version,
        ok=ok,
        error="" if ok else (result.stderr.strip().splitlines()[-1] if result.stderr.strip() else result.error),
    )
    if use_cache and ok:
        cache = _load_probe_cache()
        cache[key] = {
            "ok": True,
            "python_version": info.python_version,
            "version": info.version,
            "checked": int(time.time()),
        }
        _save_probe_cache(cache)
    return info


def find_engine(configured_dir=None, configured_python=None, probe=True):
    engine_dir = find_engine_dir(configured_dir)
    if not engine_dir:
        return EngineInfo(error="engine-not-found")
    if not probe:
        python = (_python_candidates(configured_python) or ["python3"])[0]
        return EngineInfo(
            dir=engine_dir,
            main=str(Path(engine_dir) / "main.py"),
            python=python,
            python_version=python_version(python),
        )
    errors = []
    for python in _python_candidates(configured_python):
        info = probe_engine(engine_dir, python)
        if info.ok:
            return info
        errors.append("{}: {}".format(python, info.error or "probe failed"))
    fallback = (_python_candidates(configured_python) or ["python3"])[0]
    return EngineInfo(
        dir=engine_dir,
        main=str(Path(engine_dir) / "main.py"),
        python=fallback,
        python_version=python_version(fallback),
        error="; ".join(errors[-2:]) or "no compatible python",
    )


def build_args(mode, iface, bssid=None, options=None):
    """Translate friendly options into WiFuX CLI arguments."""
    if mode not in MODES:
        raise ValueError("unknown mode: {}".format(mode))
    if not iface:
        raise ValueError("interface is required")
    opts = dict(options or {})
    args = ["-i", str(iface)]
    if bssid:
        args.extend(["-b", str(bssid)])
    if mode == "pixie":
        args.append("-K")
    elif mode == "brute":
        args.append("-B")
    elif mode == "pbc":
        args.append("--pbc")
    elif mode == "auto":
        args.append("--auto")

    if opts.get("pin"):
        args.extend(["-p", str(opts["pin"])])
    if opts.get("pixie_force"):
        args.append("-F")
    if opts.get("show_pixie_cmd"):
        args.append("-X")
    if opts.get("dts", True):
        args.append("--dts")
    if opts.get("handle_rfkill", True):
        args.append("--handle-rfkill")
    if opts.get("html_report"):
        args.append("--html-report")
    if opts.get("report_format"):
        args.extend(["--report-format", str(opts["report_format"])])
    if opts.get("detailed_report"):
        args.append("--detailed-report")
    if opts.get("json_output"):
        args.extend(["--json-output", str(opts["json_output"])])
    if opts.get("csv_output"):
        args.extend(["--csv-output", str(opts["csv_output"])])
    if opts.get("log_file"):
        args.extend(["--log-file", str(opts["log_file"])])
    if opts.get("check_vuln"):
        args.append("--check-vuln")
    if opts.get("signal_analysis"):
        args.append("--signal-analysis")
    if opts.get("mac_changer"):
        args.append("-M")
    if opts.get("ignore_locks"):
        args.append("-L")
    if opts.get("auto_vuln_list"):
        args.append("--auto-vuln-list")
    if opts.get("write_legacy"):
        args.append("--write-legacy")
    if opts.get("pin_algo"):
        args.extend(["--pin-algo", str(opts["pin_algo"])])
    if opts.get("delay") is not None:
        args.extend(["-d", str(opts["delay"])])
    if opts.get("lock_delay") is not None:
        args.extend(["--lock-delay", str(opts["lock_delay"])])
    if opts.get("max_attempts") is not None:
        args.extend(["-g", str(opts["max_attempts"])])
    if opts.get("m57_timeout") is not None:
        args.extend(["-T", str(opts["m57_timeout"])])
    if opts.get("timeout") is not None:
        args.extend(["-t", str(opts["timeout"])])
    if opts.get("auto_signal") is not None:
        args.extend(["--auto-signal", str(opts["auto_signal"])])
    if opts.get("auto_timeout") is not None:
        args.extend(["--auto-timeout", str(opts["auto_timeout"])])
    if opts.get("auto_pin_timeout") is not None:
        args.extend(["--auto-pin-timeout", str(opts["auto_pin_timeout"])])
    if opts.get("auto_reset"):
        args.append("--auto-reset")
    if opts.get("no_colors"):
        args.append("--no-colors")
    if opts.get("verbose"):
        args.append("-v")
    extra = opts.get("extra") or []
    if isinstance(extra, str):
        extra = shlex.split(extra)
    for item in extra:
        args.append(str(item))
    return args


def command_list(engine, args):
    return [engine.python, engine.main] + list(args)


def shell_command(engine, args):
    return shlex.join(command_list(engine, args))


def _log_path(prefix="wifiatk"):
    cfgmod.log_dir().mkdir(parents=True, exist_ok=True)
    return cfgmod.log_dir() / "{}-{}.log".format(prefix, time.strftime("%Y%m%d-%H%M%S"))


def run_engine(engine, args, log_path=None, use_root=True, dry_run=False, on_line=None):
    """Run the engine, stream output and return (exit_code, log_path, command)."""
    cmd = command_list(engine, args)
    display = shell_command(engine, args)
    if dry_run:
        return 0, None, display
    if use_root and not is_root():
        wrapped = root_command(cmd, non_interactive=True)
        if wrapped is None:
            return 1, None, display
        cmd = wrapped
    log_path = log_path or _log_path()
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_handle = log_path.open("a", encoding="utf-8")
    except OSError:
        log_handle = None
    header = "# wifiatk {} | {} | {}\n".format(__version__, time.strftime("%Y-%m-%d %H:%M:%S"), display)
    if log_handle:
        log_handle.write(header)
        log_handle.flush()
    env = dict(os.environ)
    env["PYTHONUNBUFFERED"] = "1"
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=engine.dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            env=env,
        )
    except OSError as exc:
        if log_handle:
            log_handle.write("failed to start: {}\n".format(exc))
            log_handle.close()
        return 1, log_path, display
    code = 1
    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            if on_line:
                on_line(line.rstrip("\n"))
            else:
                sys.stdout.write(line)
                sys.stdout.flush()
            if log_handle:
                log_handle.write(line)
                log_handle.flush()
        code = proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        code = 130
    finally:
        if log_handle:
            log_handle.write("# exit code: {}\n".format(code))
            log_handle.close()
    return code, log_path, display


def demo_attack_lines(network, mode="pixie"):
    """Realistic sample output used by --demo and the web demo."""
    ssid = getattr(network, "ssid", "") or "(hidden)"
    bssid = getattr(network, "bssid", "") or "AA:BB:CC:DD:EE:FF"
    lines = [
        "[DEMO] No real radio traffic is generated.",
        "[+] Interface : wlan0",
        "[+] Target    : {} ({})".format(ssid, bssid),
        "[+] Mode      : {}".format(mode),
    ]
    if mode == "pixie":
        lines.extend(
            [
                "[+] Starting Pixie Dust attack...",
                "[+] Sending WPS M1 message...",
                "[+] Received M2 message",
                "[+] Bruteforcing the PSK...",
                "[+] WPS PIN : 12345670",
                "[+] WPA PSK : demo-passphrase-{}".format(bssid[-5:].replace(":", "")),
                "[+] CRACKED (demo)",
            ]
        )
    elif mode == "brute":
        lines.extend(
            [
                "[+] Starting online bruteforce...",
                "[+] Trying PIN 00000000 ... failed",
                "[+] Trying PIN 00000001 ... failed",
                "[+] Trying PIN 12345670 ...",
                "[+] WPS PIN : 12345670",
                "[+] WPA PSK : demo-passphrase-{}".format(bssid[-5:].replace(":", "")),
                "[+] CRACKED (demo)",
            ]
        )
    elif mode == "auto":
        lines.extend(
            [
                "[+] Scanning WPS networks...",
                "[+] Trying Pixie Dust on {} ...".format(ssid),
                "[+] WPS PIN : 12345670",
                "[+] CRACKED (demo)",
            ]
        )
    else:
        lines.append("[+] PBC demo finished.")
    return lines


def status(config=None):
    cfg = config or cfgmod.load_config()
    info = find_engine(cfg.get("engine_path"), cfg.get("python_cmd"), probe=True)
    return info
