"""Environment checks and safe, non-destructive fixes."""

from dataclasses import dataclass

from . import config as cfgmod
from . import engine as enginemod
from . import reports as reportsmod
from .system import (
    is_root,
    is_termux,
    list_wireless_interfaces,
    preferred_interface,
    rfkill_blocked,
    run,
    su_binary,
    sudo_available,
    which,
    wpa_supplicant_running,
)

TOOLS = (
    ("iw", "iw"),
    ("iwlist", "iwlist"),
    ("wpa_supplicant", "wpa_supplicant"),
    ("wpa_cli", "wpa_cli"),
    ("pixiewps", "pixiewps"),
    ("rfkill", "rfkill"),
    ("ip", "ip"),
)

TERMUX_PACKAGES = {
    "iw": "iw",
    "iwlist": "wireless-tools",
    "wpa_supplicant": "wpa-supplicant",
    "wpa_cli": "wpa-supplicant",
    "pixiewps": "pixiewps",
    "rfkill": "util-linux",
    "ip": "iproute2",
}


@dataclass
class Check:
    id: str
    label: str
    status: str
    detail: str = ""
    suggestion: str = ""

    def as_dict(self):
        return {
            "id": self.id,
            "label": self.label,
            "status": self.status,
            "detail": self.detail,
            "suggestion": self.suggestion,
        }


def _status(ok, warn=False):
    if ok:
        return "ok"
    return "warn" if warn else "fail"


def run_checks(config=None, demo=False):
    cfg = config or cfgmod.load_config()
    checks = []

    if demo:
        checks.append(Check("demo", "Demo mode", "warn", "Real system checks are skipped in demo mode."))

    termux = is_termux()
    checks.append(
        Check(
            "termux",
            "Termux environment",
            "ok" if termux else "warn",
            "Termux detected" if termux else "Not running in Termux; commands may differ.",
            "" if termux else "Install Termux from F-Droid.",
        )
    )

    root = is_root()
    su = su_binary()
    checks.append(
        Check(
            "root",
            "Root access",
            "ok" if root else "fail",
            "Running as uid 0" if root else "Not running as root",
            "" if root else "Install Magisk/KernelSU and grant Termux root. Then run: wifiatk root",
        )
    )
    checks.append(
        Check(
            "su",
            "su / sudo helper",
            "ok" if (su or sudo_available()) else "fail",
            su or ("sudo available" if sudo_available() else "No su or sudo binary found"),
            "" if (su or sudo_available()) else "Try: wifiatk doctor --fix",
        )
    )

    engine = enginemod.find_engine(cfg.get("engine_path"), cfg.get("python_cmd"), probe=not demo)
    checks.append(
        Check(
            "engine",
            "WiFuX engine",
            "ok" if engine.dir else "fail",
            engine.dir or "Not found",
            "" if engine.dir else "Re-run the installer or set: wifiatk config --engine /path/to/WiFuX",
        )
    )
    if engine.dir:
        checks.append(
            Check(
                "python",
                "Engine Python",
                "ok" if engine.ok or demo else "fail",
                "{} ({})".format(engine.python_version or "unknown", engine.python),
                "" if engine.ok or demo else "WiFuX needs Python 3.14. Run: wifiatk doctor --fix",
            )
        )

    try:
        interfaces = list_wireless_interfaces()
    except OSError:
        interfaces = []
    selected = cfg.get("iface") or preferred_interface(interfaces)
    checks.append(
        Check(
            "iface",
            "Wireless interface",
            "ok" if interfaces else "fail",
            ", ".join(interfaces) if interfaces else "No wireless interface found",
            "" if interfaces else "Turn WiFi on and check: iw dev. If it still fails, run: wifiatk root doctor",
        )
    )
    if selected:
        checks.append(Check("iface_selected", "Selected interface", "ok", selected))

    missing = [name for name, binary in TOOLS if not which(binary)]
    checks.append(
        Check(
            "tools",
            "WPS tools",
            "ok" if not missing else "warn",
            "All required tools found" if not missing else "Missing: " + ", ".join(missing),
            "" if not missing else "pkg install " + " ".join(sorted({TERMUX_PACKAGES.get(m, m) for m in missing})),
        )
    )

    blocked = rfkill_blocked()
    if blocked is not None:
        checks.append(
            Check(
                "rfkill",
                "rfkill",
                "warn" if blocked else "ok",
                "WiFi is blocked" if blocked else "WiFi is not blocked",
                "rfkill unblock wifi" if blocked else "",
            )
        )

    if wpa_supplicant_running():
        checks.append(
            Check(
                "wpa",
                "wpa_supplicant",
                "warn",
                "wpa_supplicant is running",
                "If the engine reports a busy device: pkill wpa_supplicant",
            )
        )
    else:
        checks.append(Check("wpa", "wpa_supplicant", "ok", "Not running"))

    try:
        cfgmod.ensure_dirs()
        probe = cfgmod.data_dir() / ".write-test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        checks.append(Check("dirs", "Data directories", "ok", str(cfgmod.data_dir())))
    except OSError as exc:
        checks.append(Check("dirs", "Data directories", "fail", str(exc), "Check storage permissions."))

    return {
        "checks": checks,
        "interfaces": interfaces,
        "selected_iface": selected,
        "engine": engine.as_dict(),
        "root": root,
        "termux": termux,
    }


def summary(checks):
    counts = {"ok": 0, "warn": 0, "fail": 0}
    for check in checks:
        counts[check.status] = counts.get(check.status, 0) + 1
    return counts


def print_report(ui, checks, lang="en"):
    from .i18n import translate

    ui.title(translate("doctor.title", lang))
    icons = {"ok": ("green", "[OK]"), "warn": ("yellow", "[!]"), "fail": ("red", "[X]")}
    for check in checks:
        colour, icon = icons.get(check.status, ("grey", "[?]"))
        ui.write("  {} {:<22} {}".format(ui.paint(colour, icon), check.label, check.detail))
        if check.suggestion:
            ui.hint(check.suggestion)
    counts = summary(checks)
    ui.write("")
    ui.write(
        translate(
            "doctor.summary",
            lang,
            ok=counts.get("ok", 0),
            warn=counts.get("warn", 0),
            fail=counts.get("fail", 0),
        )
    )
    if counts.get("fail"):
        ui.write("")
        ui.info(translate("doctor.install_hint", lang))


def apply_fixes(config=None, ui=None, assume_yes=False, demo=False):
    """Create local directories and optionally install missing Termux packages."""
    messages = []
    cfgmod.ensure_dirs()
    for path in (reportsmod.wifux_sessions_dir(), reportsmod.wifux_reports_dir()):
        try:
            path.mkdir(parents=True, exist_ok=True)
            messages.append("created {}".format(path))
        except OSError as exc:
            messages.append("could not create {}: {}".format(path, exc))

    if demo or not is_termux():
        return messages

    missing = [name for name, binary in TOOLS if not which(binary)]
    packages = sorted({TERMUX_PACKAGES.get(name, name) for name in missing})
    if packages:
        if not assume_yes:
            if ui is None:
                messages.append("missing packages: " + " ".join(packages))
            elif not ui.confirm(
                "Install missing packages now? ({})".format(" ".join(packages)), default=False
            ):
                messages.append("skipped package install: " + " ".join(packages))
                packages = []
        for package in packages:
            result = run(["pkg", "install", "-y", package], timeout=600)
            messages.append("pkg install {} exit code {}".format(package, result.code))
            if result.code != 0 and result.stderr:
                messages.append(result.stderr.strip().splitlines()[-1])

    cfg = config or cfgmod.load_config()
    engine = enginemod.find_engine(cfg.get("engine_path"), cfg.get("python_cmd"), probe=True)
    if engine.ok:
        return messages
    if not engine.dir:
        messages.append("WiFuX engine not found; reinstall WifiATK")
        return messages
    if not assume_yes:
        if ui is None:
            messages.append("engine Python 3.14 is missing; run: wifiatk doctor --fix")
            return messages
        if not ui.confirm("Install or upgrade Python 3.14 for the engine now?", default=True):
            messages.append("skipped Python 3.14 install")
            return messages

    def try_pythons():
        for candidate in (which("python3.14"), which("python3"), which("python")):
            if not candidate:
                continue
            if enginemod.probe_engine(engine.dir, candidate, use_cache=False).ok:
                cfg["python_cmd"] = candidate
                cfgmod.save_config(cfg)
                messages.append("engine Python set to {}".format(candidate))
                return True
        return False

    installed = try_pythons()
    if not installed:
        result = run(["pkg", "update", "-y"], timeout=600)
        messages.append("pkg update exit code {}".format(result.code))
        result = run(["pkg", "install", "-y", "python"], timeout=900)
        messages.append("pkg install python exit code {}".format(result.code))
        if result.code != 0 and result.stderr:
            messages.append(result.stderr.strip().splitlines()[-1])
        installed = try_pythons()
    if not installed:
        show = run(["pkg", "show", "python"], timeout=30)
        for line in show.stdout.splitlines():
            if line.startswith("Version:"):
                messages.append("pkg python {}".format(line))
                break
        messages.append("running full pkg upgrade to pull Python 3.14")
        result = run(["pkg", "upgrade", "-y"], timeout=1800)
        messages.append("pkg upgrade exit code {}".format(result.code))
        if result.code != 0 and result.stderr:
            messages.append(result.stderr.strip().splitlines()[-1])
        installed = try_pythons()
    if not installed:
        uv = which("uv")
        if uv:
            result = run([uv, "python", "install", "3.14"], timeout=900)
            messages.append("uv python install 3.14 exit code {}".format(result.code))
            if result.code != 0 and result.stderr:
                messages.append(result.stderr.strip().splitlines()[-1])
            found = run([uv, "python", "find", "3.14"], timeout=30).stdout.strip()
            if found and enginemod.probe_engine(engine.dir, found, use_cache=False).ok:
                cfg["python_cmd"] = found
                cfgmod.save_config(cfg)
                messages.append("engine Python set to {}".format(found))
                return messages
        messages.append(
            "Termux Python is still older than 3.14. Run: pkg upgrade -y, then: wifiatk doctor --fix"
        )
    return messages
