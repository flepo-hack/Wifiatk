"""Environment checks and safe, non-destructive fixes."""

import os
from dataclasses import dataclass
from pathlib import Path

from . import config as cfgmod
from . import pixie as pixiemod
from . import wps as wpsmod
from .system import (
    choose_interface,
    interface_details,
    is_root,
    is_termux,
    list_wireless_interfaces,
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
    ("ip", "ip"),
)

ROOT_REPO_PACKAGES = {"wpa-supplicant", "iw", "wireless-tools", "pixiewps"}

TERMUX_PACKAGES = {
    "iw": "iw",
    "iwlist": "wireless-tools",
    "wpa_supplicant": "wpa-supplicant",
    "wpa_cli": "wpa-supplicant",
    "pixiewps": "pixiewps",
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


def pkg_path():
    """Return the absolute pkg path, even when root's PATH lacks Termux bin."""
    found = which("pkg")
    if found:
        return found
    candidates = []
    prefix = os.environ.get("PREFIX")
    if prefix:
        candidates.append(Path(prefix) / "bin" / "pkg")
    candidates.append(Path("/data/data/com.termux/files/usr/bin/pkg"))
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return ""


def _pkg_run(pkg, args, messages, timeout=900, ui=None):
    command = [pkg] + list(args)
    if ui is not None:
        ui.info("Running: " + " ".join(command))
    result = run(command, timeout=timeout)
    messages.append("{} {} exit code {}".format(Path(pkg).name, " ".join(args), result.code))
    if result.code != 0:
        detail = (result.stderr or result.stdout or result.error or "").strip().splitlines()
        if detail:
            messages.append(detail[-1])
    return result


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

    pkg = pkg_path()
    checks.append(
        Check(
            "pkg",
            "Termux pkg",
            "ok" if pkg else "fail",
            pkg or "pkg not found",
            "" if pkg else "Install Termux from F-Droid; pkg is required for doctor --fix",
        )
    )

    try:
        interfaces = list_wireless_interfaces()
    except OSError:
        interfaces = []
    selected = choose_interface(cfg.get("iface"), interfaces)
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

    scan_helpers = []
    if which("cmd") or Path("/system/bin/cmd").is_file():
        scan_helpers.append("cmd wifi")
    if which("termux-wifi-scaninfo"):
        scan_helpers.append("Termux:API")
    if which("wpa_cli"):
        scan_helpers.append("wpa_cli")
    checks.append(
        Check(
            "scan_sources",
            "Scan sources",
            "ok" if scan_helpers else "warn",
            ", ".join(scan_helpers) if scan_helpers else "No Android scan helper found",
            ""
            if scan_helpers
            else "Install Termux:API app and: pkg install termux-api; or run: wifiatk root",
        )
    )

    backend_state, backend_detail = wpsmod.backend_state(selected or "wlan0")
    checks.append(
        Check(
            "wps_backend",
            "WPS backend",
            "ok" if demo else backend_state,
            backend_detail,
            "" if backend_state != "fail" or demo else "Install it with: pkg install wpa-supplicant",
        )
    )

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

    pixie_state = pixiemod.pixie_state()
    checks.append(
        Check(
            "pixie",
            "Pixie Dust",
            "ok" if all(pixie_state.values()) else "warn",
            "pixiewps + wpa_supplicant (no monitor mode)"
            if all(pixie_state.values())
            else "Missing: " + ", ".join(k for k, v in pixie_state.items() if not v),
            ""
            if all(pixie_state.values())
            else "pkg install root-repo && pkg update -y && pkg install -y pixiewps wpa-supplicant",
        )
    )
    try:
        details = interface_details()
    except OSError:
        details = []
    monitor = [entry["name"] for entry in details if entry.get("monitor")]
    checks.append(
        Check(
            "monitor",
            "Monitor mode (reaver)",
            "ok" if monitor else "warn",
            ", ".join(monitor) if monitor else "No monitor-mode interface; reaver/bully cannot work",
            "" if monitor else "Use native Pixie Dust (no monitor mode) or a USB adapter with monitor mode",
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
                "If wpa_cli cannot connect, set the socket: wifiatk config --wpa-ctrl <dir>",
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
        "backend": {"state": backend_state, "detail": backend_detail},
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
    for path in (cfgmod.reports_dir(), cfgmod.log_dir()):
        try:
            path.mkdir(parents=True, exist_ok=True)
            messages.append("created {}".format(path))
        except OSError as exc:
            messages.append("could not create {}: {}".format(path, exc))

    if demo or not is_termux():
        return messages

    missing = [name for name, binary in TOOLS if not which(binary)]
    packages = sorted({TERMUX_PACKAGES.get(name, name) for name in missing})
    if not packages:
        messages.append("All required tools are installed.")
        return messages
    pkg = pkg_path()
    if not pkg:
        messages.append("pkg not found. Install Termux from F-Droid, then run:")
        messages.append("  pkg install -y " + " ".join(packages))
        return messages
    if not assume_yes:
        if ui is None:
            messages.append("missing packages: " + " ".join(packages))
        elif not ui.confirm(ui.t("doctor.install_prompt", packages=" ".join(packages)), default=True):
            messages.append("skipped package install: " + " ".join(packages))
            return messages

    # wpa-supplicant, iw and wireless-tools live in Termux's root repository.
    if ROOT_REPO_PACKAGES.intersection(packages):
        _pkg_run(pkg, ["update", "-y"], messages, ui=ui)
        _pkg_run(pkg, ["install", "-y", "root-repo"], messages, ui=ui)
        _pkg_run(pkg, ["update", "-y"], messages, ui=ui)

    result = _pkg_run(pkg, ["install", "-y"] + packages, messages, ui=ui)
    if result.code != 0:
        messages.append("combined install failed; retrying one package at a time")
        for package in packages:
            _pkg_run(pkg, ["install", "-y", package], messages, ui=ui)

    still = [name for name, binary in TOOLS if not which(binary)]
    if still:
        messages.append("Still missing: " + ", ".join(still))
        messages.append("Try: pkg update -y && pkg install -y " + " ".join(packages))
    else:
        messages.append("All required tools are installed.")
    if not is_root():
        messages.append("Root is required for scans and attacks. Grant it in Magisk/KernelSU, then run: wifiatk root")
    return messages
