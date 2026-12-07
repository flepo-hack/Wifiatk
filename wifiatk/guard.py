"""Authorization guardrails.

WifiATK wraps an offensive WPS engine. These checks make the legal and ethical
boundary explicit before any engine process is started.
"""

from . import config as cfgmod

CONFIRM_WORDS = ("own", "omistan", "omistan verkon", "kylla", "kyllä", "yes", "i own this")


def terms_accepted(cfg=None):
    cfg = cfg or cfgmod.load_config()
    return bool(cfg.get("accepted_terms"))


def show_terms(ui):
    ui.title(ui.t("terms.title"))
    ui.write(ui.t("terms.body"))
    ui.write("")
    ui.hint(ui.t("terms.remember"))


def ensure_terms(cfg, ui, assume_yes=False, interactive=True):
    if terms_accepted(cfg):
        return True
    show_terms(ui)
    if assume_yes:
        cfgmod.accept_terms(cfg)
        ui.warn(ui.t("terms.accepted"))
        return True
    if not interactive:
        ui.err(ui.t("guard.required"))
        return False
    answer = ui.ask(ui.t("terms.accept"), default="")
    if answer.strip().lower() in CONFIRM_WORDS:
        cfgmod.accept_terms(cfg)
        ui.ok(ui.t("terms.accepted"))
        return True
    ui.err(ui.t("terms.declined"))
    return False


def confirmation_matches(target_ssid, value):
    value = (value or "").strip().lower()
    if value in CONFIRM_WORDS:
        return True
    return bool(target_ssid) and value == str(target_ssid).strip().lower()


def confirm_ownership(target_ssid, ui, assume_yes=False, authorized=False, interactive=True):
    if authorized or assume_yes:
        ui.warn(ui.t("guard.authorized"))
        return True
    if not interactive:
        ui.err(ui.t("guard.required"))
        return False
    ui.title(ui.t("guard.title"))
    ui.kv("SSID", target_ssid or "?")
    answer = ui.ask(ui.t("guard.prompt"), default="")
    if confirmation_matches(target_ssid, answer):
        ui.ok(ui.t("guard.authorized"))
        return True
    ui.err(ui.t("guard.mismatch"))
    return False
