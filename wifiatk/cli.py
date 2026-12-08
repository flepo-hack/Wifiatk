"""Command line interface and interactive menu for WifiATK."""

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from . import __version__, guard, help_content
from . import config as cfgmod
from . import doctor as doctormod
from . import engine as enginemod
from . import reports as reportsmod
from .i18n import LANGUAGES, detect_lang
from .system import (
    Network,
    demo_scan,
    is_root,
    list_wireless_interfaces,
    normalize_bssid,
    preferred_interface,
    scan_networks,
    su_binary,
    sudo_available,
)
from .ui import UI

REPO_ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Context:
    cfg: dict
    ui: UI
    demo: bool = False
    assume_yes: bool = False
    dry_run: bool = False
    interactive: bool = True
    lang: str = "en"


def _add_common(parser, suppress=False):
    default = argparse.SUPPRESS if suppress else None
    parser.add_argument("--lang", choices=list(LANGUAGES), default=default, help="UI language (fi/en)")
    parser.add_argument("--no-color", action="store_true", default=default if suppress else False)
    parser.add_argument("--demo", action="store_true", default=default if suppress else False)
    parser.add_argument("--yes", action="store_true", default=default if suppress else False)
    parser.add_argument("--dry-run", action="store_true", default=default if suppress else False)
    parser.add_argument("--verbose", action="store_true", default=default if suppress else False)
    parser.add_argument("--non-interactive", action="store_true", default=default if suppress else False)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="wifiatk",
        description="WifiATK - a friendlier Termux front-end for the WiFuX WPS audit engine.",
    )
    _add_common(parser)
    parser.add_argument("--version", action="version", version="WifiATK {}".format(__version__))
    sub = parser.add_subparsers(dest="command")

    def command(name, help_text):
        child = sub.add_parser(name, help=help_text)
        _add_common(child, suppress=True)
        return child

    command("guided", "Guided start: check, scan, pick, attack.")
    command("menu", "Open the interactive menu.")

    scan = command("scan", "Scan nearby WPS networks.")
    scan.add_argument("--iface", help="Wireless interface (default: auto)")
    scan.add_argument("--json", action="store_true", help="Print JSON")
    scan.add_argument("--timeout", type=int, default=25, help="Scan timeout in seconds")
    scan.add_argument("--debug", action="store_true", help="Save raw scan output for diagnosis")

    attack = command("attack", "Attack one network.")
    attack.add_argument("--iface", help="Wireless interface")
    attack.add_argument("--bssid", help="Target BSSID")
    attack.add_argument("--ssid", help="Target SSID (for confirmation)")
    attack.add_argument("--mode", choices=enginemod.MODES, default="pixie", help="Attack mode")
    attack.add_argument("--pin", help="Use a specific WPS PIN")
    attack.add_argument("--pin-algo", help="WPS PIN generation algorithm")
    attack.add_argument("--report", action="store_true", help="Generate an HTML report")
    attack.add_argument("--report-format", choices=("html", "txt", "csv", "json"), help="Report format")
    attack.add_argument("--detailed-report", action="store_true")
    attack.add_argument("--json-out", help="Append JSON result to this file")
    attack.add_argument("--csv-out", help="Append CSV result to this file")
    attack.add_argument("--log", help="Engine log file")
    attack.add_argument("--check-vuln", action="store_true")
    attack.add_argument("--signal-analysis", action="store_true")
    attack.add_argument("--mac-changer", action="store_true")
    attack.add_argument("--force", action="store_true", help="Pixie force")
    attack.add_argument("--ignore-locks", action="store_true")
    attack.add_argument("--auto-vuln-list", action="store_true")
    attack.add_argument("--write-legacy", action="store_true")
    attack.add_argument("--delay", type=int, help="Delay between PIN attempts")
    attack.add_argument("--lock-delay", type=int, help="Wait after a WPS lock")
    attack.add_argument("--max-attempts", type=int, help="Max PIN attempts (0 = unlimited)")
    attack.add_argument("--m57-timeout", type=float, help="M5/M7 response timeout")
    attack.add_argument("--timeout", type=int, help="WPS response timeout")
    attack.add_argument("--extra", nargs=argparse.REMAINDER, help="Extra engine arguments")
    attack.add_argument("--authorized", action="store_true", help="Confirm you own the network")

    auto = command("auto", "Automatic sweep of all WPS networks.")
    auto.add_argument("--iface", help="Wireless interface")
    auto.add_argument("--signal", type=int, default=-85, help="Skip networks weaker than this dBm")
    auto.add_argument("--auto-timeout", type=int, help="Pixie timeout per network")
    auto.add_argument("--auto-pin-timeout", type=int, help="Timeout per PIN attempt")
    auto.add_argument("--auto-reset", action="store_true")
    auto.add_argument("--report", action="store_true")
    auto.add_argument("--log", help="Engine log file")
    auto.add_argument("--extra", nargs=argparse.REMAINDER)
    auto.add_argument("--authorized", action="store_true")

    sessions = command("sessions", "List saved bruteforce sessions.")
    sessions.add_argument("--json", action="store_true")

    resume = command("resume", "Resume a saved bruteforce session.")
    resume.add_argument("--bssid", required=True)
    resume.add_argument("--iface")
    resume.add_argument("--log")
    resume.add_argument("--authorized", action="store_true")

    reports = command("reports", "List reports and cracked networks.")
    reports.add_argument("--json", action="store_true")
    reports.add_argument("--cracked", action="store_true")
    reports.add_argument("--open", action="store_true")
    reports.add_argument("--latest", action="store_true")

    doctor = command("doctor", "Check the Termux environment.")
    doctor.add_argument("--json", action="store_true")
    doctor.add_argument("--fix", action="store_true")

    help_cmd = command("help", "Show the built-in guide.")
    help_cmd.add_argument("section", nargs="?", help="Section id")
    help_cmd.add_argument("--list", action="store_true")

    web = command("web", "Start the local web dashboard.")
    web.add_argument("--port", type=int, default=8787)
    web.add_argument("--host", default="127.0.0.1")
    web.add_argument("--open", action="store_true", help="Open the browser")
    web.add_argument("--no-browser", action="store_true")
    web.add_argument("--allow-remote", action="store_true")
    web.add_argument("--token", help="Fixed API token (testing)")

    config = sub.add_parser("config", help="Show or change settings.", conflict_handler="resolve")
    _add_common(config, suppress=True)
    config.add_argument("--show", action="store_true")
    config.add_argument("--lang", choices=list(LANGUAGES))
    config.add_argument("--iface")
    config.add_argument("--engine")
    config.add_argument("--python")
    config.add_argument("--reset-terms", action="store_true")

    root = sub.add_parser("root", help="Run WifiATK as root through su/sudo.")
    root.add_argument("root_args", nargs=argparse.REMAINDER, help="Command to run as root")

    command("engine", "Show engine status.")

    terms = command("terms", "Show or reset the terms acceptance.")
    terms.add_argument("--reset", action="store_true")

    command("update", "Update WifiATK from git.")
    command("version", "Print the version.")
    command("about", "About WifiATK and the upstream project.")
    return parser


def _get(args, name, default=False):
    return getattr(args, name, default)


def build_context(args):
    cfg = cfgmod.load_config()
    lang = getattr(args, "lang", None) or cfg.get("lang") or detect_lang(None)
    cfg["lang"] = lang
    ui = UI(lang=lang, no_color=bool(_get(args, "no_color", False)))
    interactive = (
        sys.stdin.isatty()
        and sys.stdout.isatty()
        and os.environ.get("WIFIATK_NONINTERACTIVE") != "1"
        and not bool(_get(args, "non_interactive", False))
    )
    return Context(
        cfg=cfg,
        ui=ui,
        demo=bool(_get(args, "demo", False) or cfg.get("demo")),
        assume_yes=bool(_get(args, "yes", False)),
        dry_run=bool(_get(args, "dry_run", False)),
        interactive=interactive,
        lang=lang,
    )


# ---------------------------------------------------------------------------
# Shared helpers


def resolve_iface(ctx, requested=None):
    if requested:
        return requested
    if ctx.cfg.get("iface"):
        return ctx.cfg["iface"]
    # Android always exposes wlan0 even when sysfs/iw discovery is restricted.
    return preferred_interface(list_wireless_interfaces()) or "wlan0"


def _iface_label(net):
    return net.device_name or net.model or net.manufacturer or ""


def wps_label(net, ui):
    if not net.wps:
        return "-"
    if net.wps_locked is True:
        return ui.t("scan.wps_locked")
    if net.wps_locked is False:
        return ui.t("scan.wps_open")
    return ui.t("scan.wps_yes")


def print_network_table(ui, networks):
    rows = []
    for index, net in enumerate(networks, 1):
        rows.append(
            [
                index,
                net.ssid or "(hidden)",
                net.bssid,
                net.channel or "?",
                ui.signal_bar(net.signal),
                ui.t("scan.wps_yes") if net.wps else ui.t("scan.wps_no"),
                wps_label(net, ui),
                net.security or "?",
                _iface_label(net),
            ]
        )
    ui.table(
        [
            ui.t("scan.col_num"),
            ui.t("scan.col_ssid"),
            ui.t("scan.col_bssid"),
            ui.t("scan.col_ch"),
            ui.t("scan.col_signal"),
            ui.t("scan.col_wps"),
            ui.t("scan.col_lock"),
            ui.t("scan.col_security"),
            ui.t("scan.col_vendor"),
        ],
        rows,
        aligns=["right", "left", "left", "right", "left", "center", "center", "left", "left"],
        max_widths=[3, 24, 17, 6, 18, 5, 8, 9, 20],
    )


def choose_network(ui, networks):
    if not networks:
        return None
    print_network_table(ui, networks)
    while True:
        raw = ui.ask(ui.t("scan.select"), default="")
        if not raw:
            return None
        if raw.isdigit():
            index = int(raw)
            if 1 <= index <= len(networks):
                return networks[index - 1]
        ui.err(ui.t("app.invalid"))


def choose_mode(ui):
    options = [
        ("1", ui.t("attack.mode_pixie")),
        ("2", ui.t("attack.mode_brute")),
        ("3", ui.t("attack.mode_pbc")),
        ("4", ui.t("attack.mode_auto")),
    ]
    key = ui.choose(ui.t("attack.choose_mode"), options, default="1")
    return {"1": "pixie", "2": "brute", "3": "pbc", "4": "auto"}.get(key or "1", "pixie")


def _options_from_args(args):
    return {
        "pin": getattr(args, "pin", None),
        "pin_algo": getattr(args, "pin_algo", None),
        "html_report": getattr(args, "report", False),
        "report_format": getattr(args, "report_format", None),
        "detailed_report": getattr(args, "detailed_report", False),
        "json_output": getattr(args, "json_out", None),
        "csv_output": getattr(args, "csv_out", None),
        "log_file": getattr(args, "log", None),
        "check_vuln": getattr(args, "check_vuln", False),
        "signal_analysis": getattr(args, "signal_analysis", False),
        "mac_changer": getattr(args, "mac_changer", False),
        "pixie_force": getattr(args, "force", False),
        "ignore_locks": getattr(args, "ignore_locks", False),
        "auto_vuln_list": getattr(args, "auto_vuln_list", False),
        "write_legacy": getattr(args, "write_legacy", False),
        "delay": getattr(args, "delay", None),
        "lock_delay": getattr(args, "lock_delay", None),
        "max_attempts": getattr(args, "max_attempts", None),
        "m57_timeout": getattr(args, "m57_timeout", None),
        "timeout": getattr(args, "timeout", None),
        "extra": getattr(args, "extra", None) or [],
    }


def _root_ready(ctx):
    if is_root():
        return True
    if su_binary() or sudo_available():
        return True
    ctx.ui.err(ctx.ui.t("attack.root_hint"))
    return False


def run_attack(ctx, iface, network, mode, options, authorized=False):
    if not ctx.dry_run:
        if not guard.ensure_terms(ctx.cfg, ctx.ui, assume_yes=ctx.assume_yes, interactive=ctx.interactive):
            return 1
        if not guard.confirm_ownership(
            network.ssid,
            ctx.ui,
            assume_yes=ctx.assume_yes,
            authorized=authorized,
            interactive=ctx.interactive,
        ):
            return 1
        if not _root_ready(ctx):
            return 1

    engine = enginemod.find_engine(ctx.cfg.get("engine_path"), ctx.cfg.get("python_cmd"), probe=True)
    if not engine.ok and not ctx.dry_run:
        ctx.ui.err(ctx.ui.t("attack.no_engine"))
        if engine.error:
            ctx.ui.hint(engine.error)
        ctx.ui.hint(ctx.ui.t("engine.override_hint"))
        return 1
    if not engine.python:
        engine.python = "python3"

    args = enginemod.build_args(mode, iface, network.bssid if network else None, options)
    display = enginemod.shell_command(engine, args)
    ctx.ui.title(ctx.ui.t("attack.title"))
    ctx.ui.kv(ctx.ui.t("attack.command"), display)
    if ctx.dry_run:
        ctx.ui.warn(ctx.ui.t("guard.dry_run"))
        return 0

    if ctx.demo:
        ctx.ui.info("DEMO: engine not executed.")
        for line in enginemod.demo_attack_lines(network, mode):
            ctx.ui.write(line)
        return 0

    ctx.ui.info(ctx.ui.t("attack.running"))
    code, log_path, _display = enginemod.run_engine(
        engine,
        args,
        log_path=options.get("log_file"),
        use_root=True,
        dry_run=False,
    )
    if code == 0:
        ctx.ui.ok(ctx.ui.t("attack.finished", code=code))
    elif code == 130:
        ctx.ui.warn(ctx.ui.t("attack.interrupted"))
    else:
        ctx.ui.err(ctx.ui.t("attack.failed"))
        ctx.ui.hint(ctx.ui.t("attack.finished", code=code))
        if not is_root():
            ctx.ui.hint(ctx.ui.t("attack.root_hint"))
    if log_path:
        ctx.ui.info(ctx.ui.t("attack.log_saved", path=log_path))
    ctx.ui.hint(ctx.ui.t("attack.report_hint"))
    return code


def _scan_or_demo(ctx, iface, timeout=25):
    if ctx.demo:
        ctx.ui.info(ctx.ui.t("scan.demo"))
        return demo_scan()
    if not iface:
        ctx.ui.err(ctx.ui.t("scan.iface_missing"))
        return None
    ctx.ui.info(ctx.ui.t("scan.starting"))
    return scan_networks(iface, timeout=timeout)


# ---------------------------------------------------------------------------
# Subcommands


def cmd_guided(ctx, args):
    return guided_flow(ctx)


def cmd_scan(ctx, args):
    iface = resolve_iface(ctx, args.iface)
    result = _scan_or_demo(ctx, iface, getattr(args, "timeout", 25))
    if result is None:
        return 1
    if result.error and not result.networks:
        ctx.ui.err(ctx.ui.t("error.generic", error=result.error))
        if not is_root():
            ctx.ui.hint(ctx.ui.t("scan.root_required"))
        return 1
    if getattr(args, "debug", False) and result.raw:
        cfgmod.ensure_dirs()
        path = cfgmod.log_dir() / "scan-{}.txt".format(time.strftime("%Y%m%d-%H%M%S"))
        path.write_text(result.raw, encoding="utf-8", errors="replace")
        ctx.ui.info(ctx.ui.t("scan.debug_saved", path=path))
    if getattr(args, "json", False):
        print(json.dumps(result.as_dict(), indent=2, ensure_ascii=False))
        return 0
    if not result.networks:
        ctx.ui.warn(ctx.ui.t("scan.no_networks"))
        if iface.startswith("p2p"):
            ctx.ui.hint(ctx.ui.t("scan.p2p_hint"))
        return 0
    wps_count = sum(1 for net in result.networks if net.wps)
    ctx.ui.title(ctx.ui.t("scan.title"))
    ctx.ui.info(ctx.ui.t("scan.found", count=len(result.networks), wps=wps_count))
    print_network_table(ctx.ui, result.networks)
    if wps_count == 0:
        ctx.ui.warn(ctx.ui.t("scan.no_wps", count=len(result.networks)))
        if not iface.startswith("wlan"):
            ctx.ui.hint(ctx.ui.t("scan.iface_hint"))
    if result.error:
        ctx.ui.warn(result.error)
    return 0


def cmd_attack(ctx, args):
    iface = resolve_iface(ctx, args.iface)
    if not iface:
        ctx.ui.err(ctx.ui.t("scan.iface_missing"))
        return 1
    network = None
    bssid = normalize_bssid(args.bssid) if args.bssid else ""
    if bssid:
        network = Network(bssid=bssid, ssid=args.ssid or "")
    elif ctx.interactive:
        result = _scan_or_demo(ctx, iface)
        if result is None:
            return 1
        network = choose_network(ctx.ui, result.networks)
    if network is None:
        ctx.ui.err(ctx.ui.t("scan.no_target"))
        return 1
    return run_attack(ctx, iface, network, args.mode, _options_from_args(args), authorized=args.authorized)


def cmd_auto(ctx, args):
    iface = resolve_iface(ctx, args.iface)
    if not iface:
        ctx.ui.err(ctx.ui.t("scan.iface_missing"))
        return 1
    network = Network(bssid="", ssid="(all WPS networks)")
    options = {
        "auto_signal": args.signal,
        "auto_timeout": args.auto_timeout,
        "auto_pin_timeout": args.auto_pin_timeout,
        "auto_reset": args.auto_reset,
        "html_report": args.report,
        "log_file": args.log,
        "extra": args.extra or [],
    }
    return run_attack(ctx, iface, network, "auto", options, authorized=args.authorized)


def cmd_sessions(ctx, args):
    items = reportsmod.list_sessions()
    if args.json:
        print(json.dumps(items, indent=2, ensure_ascii=False))
        return 0
    ctx.ui.title(ctx.ui.t("sessions.title"))
    if not items:
        ctx.ui.warn(ctx.ui.t("sessions.empty"))
        return 0
    rows = [
        [item.get("bssid", "?"), item.get("attempts", "?"), item.get("updated", "?"), item.get("name", "")]
        for item in items
    ]
    ctx.ui.table(
        [
            ctx.ui.t("sessions.col_bssid"),
            ctx.ui.t("sessions.col_attempts"),
            ctx.ui.t("sessions.col_updated"),
            ctx.ui.t("reports.col_file"),
        ],
        rows,
        max_widths=[17, 10, 18, 40],
    )
    return 0


def cmd_resume(ctx, args):
    iface = resolve_iface(ctx, args.iface)
    if not iface:
        ctx.ui.err(ctx.ui.t("scan.iface_missing"))
        return 1
    bssid = normalize_bssid(args.bssid)
    if not bssid:
        ctx.ui.err(ctx.ui.t("app.invalid"))
        return 1
    if not ctx.dry_run:
        if not guard.ensure_terms(ctx.cfg, ctx.ui, assume_yes=ctx.assume_yes, interactive=ctx.interactive):
            return 1
        if not guard.confirm_ownership(
            "", ctx.ui, assume_yes=ctx.assume_yes, authorized=args.authorized, interactive=ctx.interactive
        ):
            return 1
        if not _root_ready(ctx):
            return 1
    engine = enginemod.find_engine(ctx.cfg.get("engine_path"), ctx.cfg.get("python_cmd"), probe=True)
    if not engine.ok and not ctx.dry_run:
        ctx.ui.err(ctx.ui.t("attack.no_engine"))
        return 1
    extra = ["--resume-session", bssid, "--dts", "--handle-rfkill"]
    display = enginemod.shell_command(engine, ["-i", iface] + extra)
    ctx.ui.kv(ctx.ui.t("attack.command"), display)
    if ctx.dry_run:
        ctx.ui.warn(ctx.ui.t("guard.dry_run"))
        return 0
    code, log_path, _ = enginemod.run_engine(engine, ["-i", iface] + extra, log_path=args.log)
    ctx.ui.ok(ctx.ui.t("attack.finished", code=code)) if code == 0 else ctx.ui.err(ctx.ui.t("attack.failed"))
    if log_path:
        ctx.ui.info(ctx.ui.t("attack.log_saved", path=log_path))
    return code


def cmd_reports(ctx, args):
    if args.cracked:
        entries = reportsmod.load_cracked()
        if args.json:
            print(json.dumps(entries, indent=2, ensure_ascii=False))
            return 0
        ctx.ui.title(ctx.ui.t("reports.cracked"))
        if not entries:
            ctx.ui.warn(ctx.ui.t("reports.empty"))
            return 0
        rows = [[e.get("essid", ""), e.get("bssid", ""), e.get("pin", ""), e.get("psk", ""), e.get("date", "")] for e in entries]
        ctx.ui.table(
            [
                ctx.ui.t("reports.col_ssid"),
                ctx.ui.t("scan.col_bssid"),
                ctx.ui.t("reports.col_pin"),
                ctx.ui.t("reports.col_psk"),
                ctx.ui.t("reports.col_date"),
            ],
            rows,
            max_widths=[24, 17, 12, 24, 18],
        )
        return 0
    items = reportsmod.list_reports()
    if args.json:
        print(json.dumps(items, indent=2, ensure_ascii=False))
        return 0
    ctx.ui.title(ctx.ui.t("reports.title"))
    if not items:
        ctx.ui.warn(ctx.ui.t("reports.empty"))
        return 0
    rows = [[item["name"], item["size_human"], item["date"], item["path"]] for item in items]
    ctx.ui.table(
        [ctx.ui.t("reports.col_file"), ctx.ui.t("reports.col_size"), ctx.ui.t("reports.col_date"), ctx.ui.t("reports.col_path")],
        rows,
        aligns=["left", "right", "left", "left"],
        max_widths=[40, 8, 18, 60],
    )
    if args.open or args.latest:
        latest = items[0]
        if reportsmod.open_path(latest["path"]):
            ctx.ui.ok(ctx.ui.t("reports.opened", path=latest["path"]))
        else:
            ctx.ui.info(latest["path"])
    return 0


def cmd_doctor(ctx, args):
    result = doctormod.run_checks(ctx.cfg, demo=ctx.demo)
    checks = result["checks"]
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
    else:
        doctormod.print_report(ctx.ui, checks, lang=ctx.lang)
    if args.fix:
        messages = doctormod.apply_fixes(ctx.cfg, ctx.ui, assume_yes=ctx.assume_yes, demo=ctx.demo)
        for message in messages:
            ctx.ui.info(message)
        ctx.ui.ok(ctx.ui.t("doctor.fix_done"))
        if not args.json:
            result = doctormod.run_checks(ctx.cfg, demo=ctx.demo)
            checks = result["checks"]
            ctx.ui.write("")
            doctormod.print_report(ctx.ui, checks, lang=ctx.lang)
    return 0 if not any(c.status == "fail" for c in checks) else 1


def cmd_help(ctx, args):
    if args.list:
        for section in help_content.get_sections(ctx.lang):
            print("{:<16} {}".format(section["id"], section["title"]))
        return 0
    if args.section:
        text = help_content.render_section(args.section, ctx.lang)
        if not text:
            ctx.ui.err(ctx.ui.t("app.invalid"))
            return 1
        ctx.ui.pager(text, title=ctx.ui.t("help.title"))
        return 0
    return help_flow(ctx)


def cmd_web(ctx, args):
    from .web import serve

    if args.host not in ("127.0.0.1", "localhost", "::1") and not args.allow_remote:
        ctx.ui.err(ctx.ui.t("web.remote_warning"))
        ctx.ui.hint("Add --allow-remote if you really mean it.")
        return 1
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        ctx.ui.warn(ctx.ui.t("web.remote_warning"))
    return serve(
        ctx.cfg,
        host=args.host,
        port=args.port,
        demo=ctx.demo,
        open_browser=args.open and not args.no_browser,
        token=args.token,
        ui=ctx.ui,
    )


def cmd_config(ctx, args):
    changed = False
    lang = getattr(args, "lang", None)
    iface = getattr(args, "iface", None)
    engine_path = getattr(args, "engine", None)
    python_cmd = getattr(args, "python", None)
    reset_terms = getattr(args, "reset_terms", False)
    show = getattr(args, "show", False)
    if lang:
        ctx.cfg["lang"] = lang
        changed = True
    if iface:
        ctx.cfg["iface"] = iface
        changed = True
    if engine_path:
        ctx.cfg["engine_path"] = engine_path
        changed = True
    if python_cmd:
        ctx.cfg["python_cmd"] = python_cmd
        changed = True
    if reset_terms:
        cfgmod.reset_terms(ctx.cfg)
        changed = True
    if changed:
        cfgmod.save_config(ctx.cfg)
        ctx.ui.ok(ctx.ui.t("settings.saved"))
    if show or not changed:
        ctx.ui.title(ctx.ui.t("settings.title"))
        ctx.ui.kv("lang", ctx.cfg.get("lang"))
        ctx.ui.kv("iface", ctx.cfg.get("iface") or "(auto)")
        ctx.ui.kv("engine", ctx.cfg.get("engine_path") or "(auto)")
        ctx.ui.kv("python", ctx.cfg.get("python_cmd") or "(auto)")
        ctx.ui.kv("terms", "accepted" if ctx.cfg.get("accepted_terms") else "not accepted")
        ctx.ui.hint(ctx.ui.t("settings.config_path", path=cfgmod.config_path()))
    return 0


def cmd_engine(ctx, args):
    info = enginemod.find_engine(ctx.cfg.get("engine_path"), ctx.cfg.get("python_cmd"), probe=True)
    ctx.ui.title(ctx.ui.t("engine.title"))
    if not info.dir:
        ctx.ui.err(ctx.ui.t("engine.not_found"))
        ctx.ui.hint(ctx.ui.t("engine.override_hint"))
        return 1
    ctx.ui.kv(ctx.ui.t("engine.path"), info.dir)
    ctx.ui.kv(ctx.ui.t("engine.python"), info.python)
    ctx.ui.kv(ctx.ui.t("engine.python_version"), info.python_version or "?")
    ctx.ui.kv(ctx.ui.t("engine.version"), info.version or "?")
    if info.ok:
        ctx.ui.ok(ctx.ui.t("engine.probe_ok"))
        return 0
    ctx.ui.err(ctx.ui.t("engine.probe_fail", error=info.error or "?"))
    ctx.ui.hint(ctx.ui.t("doctor.python_bad"))
    return 1


def cmd_terms(ctx, args):
    if args.reset:
        cfgmod.reset_terms(ctx.cfg)
        ctx.ui.ok(ctx.ui.t("settings.saved"))
        return 0
    guard.show_terms(ctx.ui)
    ctx.ui.kv("accepted", "yes" if ctx.cfg.get("accepted_terms") else "no")
    if ctx.cfg.get("accepted_at"):
        ctx.ui.kv("accepted_at", ctx.cfg["accepted_at"])
    return 0


def _option_value(items, name):
    try:
        index = items.index(name)
    except ValueError:
        return ""
    return items[index + 1] if index + 1 < len(items) else ""


def cmd_root(ctx, args):
    inner = list(getattr(args, "root_args", []) or [])
    if inner and inner[0] == "--":
        inner = inner[1:]
    if inner and inner[0] == "root":
        inner = inner[1:]
    if not inner:
        inner = ["menu"]
    if is_root():
        ctx.ui.ok(ctx.ui.t("root.already"))
        return main(inner)

    # Resolve every interactive prompt before escalating. Some su builds do
    # not forward stdin to the child, which would make the child decline.
    dry_run = "--dry-run" in inner
    terms_needed = inner[0] in ("menu", "guided", "attack", "auto", "resume")
    if not dry_run and terms_needed and not guard.terms_accepted(ctx.cfg):
        if not guard.ensure_terms(
            ctx.cfg, ctx.ui, assume_yes=ctx.assume_yes, interactive=ctx.interactive
        ):
            return 1
    if not dry_run and inner[0] in ("attack", "resume") and "--authorized" not in inner:
        target = _option_value(inner, "--ssid") or _option_value(inner, "--bssid")
        if not guard.confirm_ownership(
            target,
            ctx.ui,
            assume_yes=ctx.assume_yes,
            authorized=False,
            interactive=ctx.interactive,
        ):
            return 1
        inner.append("--authorized")

    python = sys.executable or "python3"
    repo = str(REPO_ROOT)
    exports = ["export PYTHONPATH={}".format(shlex.quote(repo))]
    exports.append("export HOME={}".format(shlex.quote(str(Path.home()))))
    prefix = os.environ.get("PREFIX")
    if prefix:
        exports.append("export PREFIX={}".format(shlex.quote(prefix)))
    home = os.environ.get("WIFIATK_HOME")
    if home:
        exports.append("export WIFIATK_HOME={}".format(shlex.quote(home)))
    command_line = "{} && cd {} && exec {} -m wifiatk {}".format(
        " && ".join(exports),
        shlex.quote(repo),
        shlex.quote(python),
        " ".join(shlex.quote(str(item)) for item in inner),
    )
    ctx.ui.info(ctx.ui.t("root.starting"))
    sudo = shutil.which("sudo")
    if sudo:
        return subprocess.call([sudo, "-E", "sh", "-c", command_line])
    su = su_binary()
    if su:
        return subprocess.call([su, "-c", command_line])
    ctx.ui.err(ctx.ui.t("root.missing"))
    return 1


def cmd_update(ctx, args):
    if not (REPO_ROOT / ".git").is_dir():
        ctx.ui.warn(ctx.ui.t("update.not_repo"))
        return 1
    ctx.ui.info(ctx.ui.t("update.checking"))
    result = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "pull", "--ff-only"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    ctx.ui.write(result.stdout.strip())
    if result.returncode == 0:
        ctx.ui.ok(ctx.ui.t("update.done"))
        return 0
    ctx.ui.err(ctx.ui.t("update.failed", error="git pull"))
    return 1


def cmd_version(ctx, args):
    print("WifiATK {}".format(__version__))
    return 0


def cmd_about(ctx, args):
    ctx.ui.title(ctx.ui.t("about.title"))
    ctx.ui.write(ctx.ui.t("about.body", version=__version__))
    ctx.ui.write("")
    ctx.ui.write(ctx.ui.t("about.upstream"))
    ctx.ui.write(ctx.ui.t("about.license"))
    return 0


# ---------------------------------------------------------------------------
# Interactive flows


def _status_line(ctx):
    root = ctx.ui.t("status.root") if is_root() else ctx.ui.t("status.no_root")
    if ctx.demo:
        root += " / " + ctx.ui.t("status.demo")
    iface = ctx.cfg.get("iface") or preferred_interface(list_wireless_interfaces()) or "?"
    return "{}  |  {}: {}  |  v{}".format(root, ctx.ui.t("app.interface"), iface, __version__)


def _scan_and_pick(ctx, iface):
    result = _scan_or_demo(ctx, iface)
    if result is None:
        return None
    if result.error and not result.networks:
        ctx.ui.err(ctx.ui.t("error.generic", error=result.error))
        if not is_root():
            ctx.ui.hint(ctx.ui.t("scan.root_required"))
        return None
    if not result.networks:
        ctx.ui.warn(ctx.ui.t("scan.no_networks"))
        if iface.startswith("p2p"):
            ctx.ui.hint(ctx.ui.t("scan.p2p_hint"))
        return None
    wps_count = sum(1 for net in result.networks if net.wps)
    ctx.ui.info(ctx.ui.t("scan.found", count=len(result.networks), wps=wps_count))
    if wps_count == 0:
        ctx.ui.warn(ctx.ui.t("scan.no_wps", count=len(result.networks)))
        return None
    return choose_network(ctx.ui, result.networks)


def _ask_options(ctx):
    ui = ctx.ui
    ui.title(ui.t("attack.options"))
    options = {}
    options["html_report"] = ui.confirm(ui.t("attack.opt_report"), default=True)
    options["check_vuln"] = ui.confirm(ui.t("attack.opt_check"), default=False)
    options["signal_analysis"] = ui.confirm(ui.t("attack.opt_signal"), default=False)
    return options


def guided_flow(ctx):
    ui = ctx.ui
    ui.clear()
    ui.banner(demo=ctx.demo)
    if not guard.ensure_terms(ctx.cfg, ui, assume_yes=ctx.assume_yes):
        return 1
    result = doctormod.run_checks(ctx.cfg, demo=ctx.demo)
    checks = result["checks"]
    fails = [c for c in checks if c.status == "fail"]
    if fails:
        doctormod.print_report(ui, checks, lang=ctx.lang)
        ui.warn("Fix the errors above first, or run: wifiatk doctor --fix")
        if not ui.confirm("Continue anyway?", default=False):
            ui.pause()
            return 1
    iface = resolve_iface(ctx)
    if not iface:
        ui.err(ui.t("scan.iface_missing"))
        ui.pause()
        return 1
    network = _scan_and_pick(ctx, iface)
    if not network:
        ui.pause()
        return 1
    mode = choose_mode(ui)
    options = _ask_options(ctx)
    code = run_attack(ctx, iface, network, mode, options)
    ui.pause()
    return code


def scan_flow(ctx):
    iface = resolve_iface(ctx)
    if not iface:
        ctx.ui.err(ctx.ui.t("scan.iface_missing"))
        ctx.ui.pause()
        return 1
    result = _scan_or_demo(ctx, iface)
    if result is None:
        ctx.ui.pause()
        return 1
    if result.networks:
        print_network_table(ctx.ui, result.networks)
        if ctx.ui.confirm(ctx.ui.t("menu.attack") + "?", default=False):
            network = choose_network(ctx.ui, result.networks)
            if network:
                mode = choose_mode(ctx.ui)
                run_attack(ctx, iface, network, mode, _ask_options(ctx))
    else:
        ctx.ui.warn(ctx.ui.t("scan.empty"))
    ctx.ui.pause()
    return 0


def attack_flow(ctx):
    iface = resolve_iface(ctx)
    if not iface:
        ctx.ui.err(ctx.ui.t("scan.iface_missing"))
        ctx.ui.pause()
        return 1
    network = _scan_and_pick(ctx, iface)
    if not network:
        ctx.ui.pause()
        return 1
    mode = choose_mode(ctx.ui)
    options = _ask_options(ctx)
    code = run_attack(ctx, iface, network, mode, options)
    ctx.ui.pause()
    return code


def auto_flow(ctx):
    iface = resolve_iface(ctx)
    if not iface:
        ctx.ui.err(ctx.ui.t("scan.iface_missing"))
        ctx.ui.pause()
        return 1
    ctx.ui.title(ctx.ui.t("menu.auto"))
    ctx.ui.write(ctx.ui.t("attack.describe_auto"))
    if not guard.ensure_terms(ctx.cfg, ctx.ui, assume_yes=ctx.assume_yes, interactive=ctx.interactive):
        ctx.ui.pause()
        return 1
    if not guard.confirm_ownership(
        "(all WPS networks)", ctx.ui, assume_yes=ctx.assume_yes, interactive=ctx.interactive
    ):
        ctx.ui.pause()
        return 1
    network = Network(bssid="", ssid="(all WPS networks)")
    code = run_attack(ctx, iface, network, "auto", {"html_report": True}, authorized=True)
    ctx.ui.pause()
    return code


def sessions_flow(ctx):
    cmd_sessions(ctx, argparse.Namespace(json=False))
    items = reportsmod.list_sessions()
    if items and ctx.ui.confirm(ctx.ui.t("sessions.resume") + "?", default=False):
        bssid = ctx.ui.ask("BSSID", default=items[0].get("bssid", ""))
        if bssid:
            cmd_resume(
                ctx,
                argparse.Namespace(bssid=bssid, iface=None, log=None, authorized=False),
            )
    ctx.ui.pause()
    return 0


def reports_flow(ctx):
    cmd_reports(ctx, argparse.Namespace(json=False, cracked=False, open=False, latest=False))
    if ctx.ui.confirm(ctx.ui.t("reports.cracked") + "?", default=False):
        cmd_reports(ctx, argparse.Namespace(json=False, cracked=True, open=False, latest=False))
    if reportsmod.latest_report() and ctx.ui.confirm(ctx.ui.t("reports.open") + "?", default=False):
        cmd_reports(ctx, argparse.Namespace(json=False, cracked=False, open=True, latest=True))
    ctx.ui.pause()
    return 0


def doctor_flow(ctx):
    result = doctormod.run_checks(ctx.cfg, demo=ctx.demo)
    doctormod.print_report(ctx.ui, result["checks"], lang=ctx.lang)
    if any(c.status in ("fail", "warn") for c in result["checks"]):
        if ctx.ui.confirm("Apply safe fixes?", default=False):
            for message in doctormod.apply_fixes(ctx.cfg, ctx.ui, assume_yes=False, demo=ctx.demo):
                ctx.ui.info(message)
            ctx.ui.ok(ctx.ui.t("doctor.fix_done"))
    ctx.ui.pause()
    return 0


def help_flow(ctx):
    sections = help_content.get_sections(ctx.lang)
    options = [(str(i + 1), section["title"]) for i, section in enumerate(sections)]
    options.append(("a", ctx.ui.t("help.all")))
    options.append(("0", ctx.ui.t("app.back")))
    key = ctx.ui.choose(ctx.ui.t("help.pick"), options, default="0")
    if key in (None, "0"):
        return 0
    if key == "a":
        ctx.ui.pager(help_content.render_all(ctx.lang), title=ctx.ui.t("help.title"))
        return 0
    try:
        index = int(key) - 1
        section = sections[index]
    except (ValueError, IndexError):
        return 0
    ctx.ui.pager(help_content.render_section(section["id"], ctx.lang), title=ctx.ui.t("help.title"))
    return 0


def web_flow(ctx):
    port = ctx.ui.ask("Port", default="8787")
    try:
        port = int(port)
    except ValueError:
        port = 8787
    from .web import serve

    return serve(ctx.cfg, host="127.0.0.1", port=port, demo=ctx.demo, open_browser=True, ui=ctx.ui)


def settings_flow(ctx):
    options = [
        ("1", ctx.ui.t("settings.lang")),
        ("2", ctx.ui.t("settings.iface")),
        ("3", ctx.ui.t("settings.engine")),
        ("4", ctx.ui.t("settings.show")),
        ("0", ctx.ui.t("app.back")),
    ]
    key = ctx.ui.choose(ctx.ui.t("settings.title"), options, default="0")
    if key == "1":
        lang = ctx.ui.ask("fi/en", default=ctx.lang)
        if lang in LANGUAGES:
            ctx.cfg["lang"] = lang
            ctx.ui.lang = lang
            cfgmod.save_config(ctx.cfg)
            ctx.ui.ok(ctx.ui.t("settings.saved"))
    elif key == "2":
        iface = ctx.ui.ask(ctx.ui.t("app.interface"), default=ctx.cfg.get("iface") or "")
        if iface:
            ctx.cfg["iface"] = iface
            cfgmod.save_config(ctx.cfg)
            ctx.ui.ok(ctx.ui.t("settings.saved"))
    elif key == "3":
        path = ctx.ui.ask(ctx.ui.t("engine.path"), default=ctx.cfg.get("engine_path") or "")
        if path:
            ctx.cfg["engine_path"] = path
            cfgmod.save_config(ctx.cfg)
            ctx.ui.ok(ctx.ui.t("settings.saved"))
    elif key == "4":
        cmd_config(ctx, argparse.Namespace(show=True))
    ctx.ui.pause()
    return 0


def engine_flow(ctx):
    cmd_engine(ctx, argparse.Namespace())
    ctx.ui.pause()
    return 0


def about_flow(ctx):
    cmd_about(ctx, argparse.Namespace())
    ctx.ui.write("")
    guard.show_terms(ctx.ui)
    ctx.ui.pause()
    return 0


def interactive(ctx):
    ui = ctx.ui
    if not guard.ensure_terms(
        ctx.cfg, ui, assume_yes=ctx.assume_yes, interactive=ctx.interactive
    ):
        return 1
    while True:
        ui.clear()
        ui.banner(demo=ctx.demo)
        ui.write("  " + ui.paint("grey", _status_line(ctx)))
        ui.rule()
        options = [
            ("1", ui.t("menu.guided")),
            ("2", ui.t("menu.scan")),
            ("3", ui.t("menu.attack")),
            ("4", ui.t("menu.auto")),
            ("5", ui.t("menu.sessions")),
            ("6", ui.t("menu.reports")),
            ("7", ui.t("menu.doctor")),
            ("8", ui.t("menu.help")),
            ("9", ui.t("menu.web")),
            ("10", ui.t("menu.settings")),
            ("11", ui.t("menu.engine")),
            ("12", ui.t("menu.about")),
            ("0", ui.t("app.exit")),
        ]
        for key, label in options:
            ui.write("  {}  {}".format(ui.paint("green", "{:>2}".format(key)), label))
        ui.rule()
        choice = ui.ask(ui.t("menu.prompt"), default="")
        actions = {
            "1": guided_flow,
            "2": scan_flow,
            "3": attack_flow,
            "4": auto_flow,
            "5": sessions_flow,
            "6": reports_flow,
            "7": doctor_flow,
            "8": help_flow,
            "9": web_flow,
            "10": settings_flow,
            "11": engine_flow,
            "12": about_flow,
        }
        if choice in ("0", "q", "exit", ""):
            ui.write("")
            ui.write(ui.paint("grey", "  Stay safe. Test only your own networks."))
            return 0
        action = actions.get(choice)
        if not action:
            ui.err(ui.t("app.invalid"))
            time.sleep(0.6)
            continue
        try:
            action(ctx)
        except KeyboardInterrupt:
            ui.write("")
            ui.warn(ui.t("app.cancelled"))
        except Exception as exc:  # keep the menu alive on unexpected errors
            ui.err(ui.t("error.generic", error=exc))
            ui.pause()


# ---------------------------------------------------------------------------
# Entry point


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    ctx = build_context(args)
    if args.command in (None, "menu"):
        return interactive(ctx)
    if args.command == "guided":
        return cmd_guided(ctx, args)
    if args.command == "scan":
        return cmd_scan(ctx, args)
    if args.command == "attack":
        return cmd_attack(ctx, args)
    if args.command == "auto":
        return cmd_auto(ctx, args)
    if args.command == "sessions":
        return cmd_sessions(ctx, args)
    if args.command == "resume":
        return cmd_resume(ctx, args)
    if args.command == "reports":
        return cmd_reports(ctx, args)
    if args.command == "doctor":
        return cmd_doctor(ctx, args)
    if args.command == "help":
        return cmd_help(ctx, args)
    if args.command == "web":
        return cmd_web(ctx, args)
    if args.command == "config":
        return cmd_config(ctx, args)
    if args.command == "root":
        return cmd_root(ctx, args)
    if args.command == "engine":
        return cmd_engine(ctx, args)
    if args.command == "terms":
        return cmd_terms(ctx, args)
    if args.command == "update":
        return cmd_update(ctx, args)
    if args.command == "version":
        return cmd_version(ctx, args)
    if args.command == "about":
        return cmd_about(ctx, args)
    parser.print_help()
    return 1
