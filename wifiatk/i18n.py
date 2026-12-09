"""Bilingual UI strings (Finnish / English).

The UI is Finnish-first when the device locale is Finnish, English otherwise.
Every key must exist in both languages; ``tests/test_i18n.py`` enforces that.
"""

import os

LANGUAGES = ("fi", "en")
DEFAULT_LANG = "en"

STRINGS = {
    # Generic
    "app.tagline": {
        "fi": "WPS-auditointi Termuxissa - helpommin, selkeammin, turvallisemmin.",
        "en": "WPS auditing in Termux - easier, clearer, safer.",
    },
    "app.choose": {"fi": "Valitse", "en": "Choose"},
    "app.back": {"fi": "Takaisin", "en": "Back"},
    "app.exit": {"fi": "Lopeta", "en": "Exit"},
    "app.yes": {"fi": "kyllä", "en": "yes"},
    "app.no": {"fi": "ei", "en": "no"},
    "app.press_enter": {"fi": "Paina Enter jatkaaksesi...", "en": "Press Enter to continue..."},
    "app.cancelled": {"fi": "Peruutettu.", "en": "Cancelled."},
    "app.invalid": {"fi": "Virheellinen valinta.", "en": "Invalid choice."},
    "app.no_tty": {
        "fi": "Interaktiivinen valikko tarvitsee päätteen. Aja: wifiatk (tavallisena) tai wifiatk root <komento>.",
        "en": "The interactive menu needs a terminal. Run: wifiatk (normal) or wifiatk root <command>.",
    },
    "app.unknown": {"fi": "tuntematon", "en": "unknown"},
    "app.none": {"fi": "ei mitään", "en": "none"},
    "app.language": {"fi": "Kieli", "en": "Language"},
    "app.interface": {"fi": "Verkkoliittymä", "en": "Interface"},
    "app.target": {"fi": "Kohde", "en": "Target"},
    "app.mode": {"fi": "Tila", "en": "Mode"},
    "app.status": {"fi": "Tila", "en": "Status"},
    "app.yesno": {"fi": "kyllä/ei", "en": "yes/no"},

    # Banner / status
    "banner.subtitle": {
        "fi": "WPS-auditointi terminaaliin",
        "en": "WPS audit console for Termux",
    },
    "status.root": {"fi": "ROOT", "en": "ROOT"},
    "status.no_root": {"fi": "EI ROOTIA", "en": "NO ROOT"},
    "status.demo": {"fi": "DEMO", "en": "DEMO"},
    "status.ready": {"fi": "Valmis", "en": "Ready"},
    "status.missing": {"fi": "Puuttuu", "en": "Missing"},
    "status.ok": {"fi": "OK", "en": "OK"},
    "status.warn": {"fi": "HUOM", "en": "WARN"},
    "status.fail": {"fi": "VIRHE", "en": "FAIL"},

    # Terms / safety
    "terms.title": {"fi": "Käyttöehdot ja turvallisuus", "en": "Terms of use and safety"},
    "terms.body": {
        "fi": (
            "WifiATK on työkalu omien tai luvallisten WiFi-verkkojen WPS-asetusten\n"
            "auditointiin. WPS-käyttö on sallittua vain verkossa, jonka omistat tai\n"
            "jonka testaamiseen sinulla on kirjallinen lupa.\n\n"
            "Luvaton verkkoon tunkeutuminen on rikos. Tekijä vastaa käytöksestään.\n"
            "WifiATK ei lähetä tietoja mihinkään; kaikki pysyy laitteellasi."
        ),
        "en": (
            "WifiATK audits WPS settings on networks you own or are authorized to test.\n"
            "Only use it on a network you own or have written permission to test.\n\n"
            "Unauthorized access to a network is a crime. You are responsible for your use.\n"
            "WifiATK sends no data anywhere; everything stays on your device."
        ),
    },
    "terms.accept": {
        "fi": "Kirjoita OWN vahvistaaksesi, että sinulla on lupa testata verkkojasi",
        "en": "Type OWN to confirm you are authorized to test your networks",
    },
    "terms.accepted": {"fi": "Käyttöehdot hyväksytty.", "en": "Terms accepted."},
    "terms.declined": {
        "fi": "Käyttöehdot hylatty. WifiATK ei käynnisty.",
        "en": "Terms declined. WifiATK will not start.",
    },
    "terms.remember": {
        "fi": "Hyväksyntä tallennetaan paikallisesti. Voit nollata sen: wifiatk terms --reset",
        "en": "Acceptance is stored locally. Reset it with: wifiatk terms --reset",
    },
    "guard.title": {"fi": "Vahvista lupa", "en": "Confirm authorization"},
    "guard.prompt": {
        "fi": "Kirjoita kohdeverkon SSID tai OWN vahvistaaksesi luvan",
        "en": "Type the target SSID or OWN to confirm authorization",
    },
    "guard.mismatch": {
        "fi": "Vahvistus ei vastaa kohdetta. Hyväksy vain verkko, jonka omistat.",
        "en": "Confirmation does not match. Only approve a network you own.",
    },
    "guard.authorized": {"fi": "Lupa vahvistettu.", "en": "Authorization confirmed."},
    "guard.required": {
        "fi": "Ei-interaktiivinen ajo vaatii --authorized -lipun. Käytä --dry-run ensin.",
        "en": "Non-interactive runs require --authorized. Use --dry-run first.",
    },
    "guard.dry_run": {
        "fi": "Dry-run: komento tulostetaan, mutta sitä ei ajeta.",
        "en": "Dry-run: the command is printed but not executed.",
    },

    # Menu
    "menu.title": {"fi": "Päävalikko", "en": "Main menu"},
    "menu.guided": {"fi": "Ohjattu aloitus (suositus)", "en": "Guided start (recommended)"},
    "menu.scan": {"fi": "Skannaa verkot", "en": "Scan networks"},
    "menu.attack": {"fi": "Hyökkää valittuun verkkoon", "en": "Attack a network"},
    "menu.auto": {"fi": "Automaattinen kiertue (--auto)", "en": "Automatic sweep (--auto)"},
    "menu.audit": {"fi": "Audit: Pixie Dust + PIN", "en": "Audit: Pixie Dust + PIN"},
    "menu.sessions": {"fi": "Tallennetut istunnot", "en": "Saved sessions"},
    "menu.reports": {"fi": "Raportit ja tulokset", "en": "Reports and results"},
    "menu.doctor": {"fi": "Lääkäri: ympäristön tarkistus", "en": "Doctor: environment check"},
    "menu.help": {"fi": "Ohjeet ja opas", "en": "Help and guide"},
    "menu.web": {"fi": "Web-käyttöliittymä", "en": "Web dashboard"},
    "menu.settings": {"fi": "Asetukset", "en": "Settings"},
    "menu.about": {"fi": "Tietoja ja käyttöehdot", "en": "About and terms"},
    "menu.engine": {"fi": "WPS-taustan tila", "en": "WPS backend status"},
    "menu.prompt": {"fi": "Valitse numero", "en": "Pick a number"},

    # Scan
    "scan.title": {"fi": "Verkkoskannaus", "en": "Network scan"},
    "scan.starting": {"fi": "Skannataan lähellä olevia verkkoja...", "en": "Scanning nearby networks..."},
    "scan.iface_missing": {
        "fi": "Langatonta verkkoliittymää ei löytynyt. Tarkista WiFi ja aja: wifiatk doctor",
        "en": "No wireless interface found. Check WiFi and run: wifiatk doctor",
    },
    "scan.root_required": {
        "fi": "Skannaus vaatii rootin. Aja: wifiatk root scan",
        "en": "Scanning requires root. Run: wifiatk root scan",
    },
    "scan.empty": {
        "fi": "Ei WPS-verkkoja. Siirrä laitetta lähemmäs reititintä ja yritä uudelleen.",
        "en": "No WPS networks found. Move closer to the router and try again.",
    },
    "scan.no_networks": {
        "fi": "Ei verkkoja. Tarkista että WiFi on päällä ja liittymä on wlan0. Siirry lähemmäs reititintä.",
        "en": "No networks found. Check that WiFi is on and the interface is wlan0. Move closer to the router.",
    },
    "scan.no_wps": {
        "fi": "Löytyi {count} verkkoa, mutta ei WPS-verkkoja. Kytke WPS päälle reitittimessä.",
        "en": "Found {count} networks but none advertise WPS. Enable WPS on the router.",
    },
    "scan.no_wps_targets": {
        "fi": "Ei WPS-verkkoja. Kytke WPS päälle reitittimessä tai siirry lähemmäs.",
        "en": "No WPS networks. Enable WPS on the router or move closer.",
    },
    "scan.p2p_hint": {
        "fi": "p2p0 ei ole pää-WiFi. Kokeile: wifiatk config --iface wlan0",
        "en": "p2p0 is not the main WiFi interface. Try: wifiatk config --iface wlan0",
    },
    "scan.iface_hint": {
        "fi": "Kokeile pääliittymää: wifiatk scan --iface wlan0",
        "en": "Try the main WiFi interface: wifiatk scan --iface wlan0",
    },
    "scan.debug_saved": {
        "fi": "Raakaskannaus tallennettu: {path}",
        "en": "Raw scan saved: {path}",
    },
    "scan.found": {"fi": "Löytyi {count} verkkoa ({wps} WPS).", "en": "Found {count} networks ({wps} WPS)."},
    "scan.demo": {"fi": "DEMO-tila: esimerkkidataa, ei oikea skannaus.", "en": "DEMO mode: sample data, not a real scan."},
    "scan.col_num": {"fi": "#", "en": "#"},
    "scan.col_ssid": {"fi": "SSID", "en": "SSID"},
    "scan.col_bssid": {"fi": "BSSID", "en": "BSSID"},
    "scan.col_ch": {"fi": "Kanava", "en": "Ch"},
    "scan.col_signal": {"fi": "Signaali", "en": "Signal"},
    "scan.col_wps": {"fi": "WPS", "en": "WPS"},
    "scan.col_lock": {"fi": "Lukko", "en": "Lock"},
    "scan.col_vendor": {"fi": "Laite", "en": "Device"},
    "scan.col_security": {"fi": "Suojaus", "en": "Security"},
    "scan.wps_open": {"fi": "auki", "en": "open"},
    "scan.wps_locked": {"fi": "lukittu", "en": "locked"},
    "scan.wps_yes": {"fi": "kyllä", "en": "yes"},
    "scan.wps_no": {"fi": "ei", "en": "no"},
    "scan.select": {"fi": "Valitse verkon numero", "en": "Select network number"},
    "scan.rescan": {"fi": "Skannaa uudelleen", "en": "Scan again"},
    "scan.no_target": {"fi": "Kohdettä ei valittu.", "en": "No target selected."},

    # Attack
    "attack.title": {"fi": "Hyökkäys", "en": "Attack"},
    "attack.mode_brute": {"fi": "PIN-yritys (oletus-PINit, natiivi)", "en": "PIN attempt (default PINs, native)"},
    "attack.mode_pbc": {"fi": "PBC / painonappi (natiivi)", "en": "PBC / push button (native)"},
    "attack.mode_pixie": {"fi": "Pixie Dust (wpa_supplicant + pixiewps, ei monitor-tilaa)", "en": "Pixie Dust (wpa_supplicant + pixiewps, no monitor mode)"},
    "attack.mode_auto": {"fi": "Auto: kokeile kaikki WPS-verkot", "en": "Auto: try all WPS networks"},
    "attack.choose_mode": {"fi": "Valitse hyökkäystapa", "en": "Choose attack mode"},
    "attack.describe_pixie": {
        "fi": "Pixie Dust lukee WPS-kättelyn wpa_supplicantista ja ratkaisee PINin pixiewpsillä. Ei vaadi monitor-tilaa.",
        "en": "Pixie Dust reads the WPS exchange from wpa_supplicant and recovers the PIN with pixiewps. No monitor mode needed.",
    },
    "attack.describe_brute": {
        "fi": "Bruteforce kokeilee PIN-koodeja yksi kerrallaan. Voi kestää kauan ja lukita reitittimen.",
        "en": "Bruteforce tries PINs one by one. It can take a long time and lock the router.",
    },
    "attack.describe_pbc": {
        "fi": "PBC vaatii reitittimen painonapin painamisen. Käytetään harvoin.",
        "en": "PBC requires pressing the router button. Rarely used.",
    },
    "attack.describe_auto": {
        "fi": "Auto käy läpi kaikki WPS-verkot kerran: Pixie, oletus-PINit ja ehdotetut PINit.",
        "en": "Auto tries every WPS network once: Pixie, default PINs and suggested PINs.",
    },
    "attack.options": {"fi": "Lisävalinnat", "en": "Extra options"},
    "attack.opt_report": {"fi": "HTML-raportti onnistumisesta", "en": "HTML report on success"},
    "attack.opt_json": {"fi": "Tallenna JSON-tulos", "en": "Save JSON result"},
    "attack.opt_csv": {"fi": "Tallenna CSV-tulos", "en": "Save CSV result"},
    "attack.opt_log": {"fi": "Kirjoita loki tiedostoon", "en": "Write a log file"},
    "attack.opt_check": {"fi": "Tarkista haavoittuvuus ennen hyökkäystä", "en": "Check vulnerability before attack"},
    "attack.opt_signal": {"fi": "Analysoi signaali ennen hyökkäystä", "en": "Analyze signal before attack"},
    "attack.opt_mac": {"fi": "Vaihda MAC-osoite brute-force-yrityksissä", "en": "Change MAC per bruteforce attempt"},
    "attack.opt_force": {"fi": "Pixie force (koko alue)", "en": "Pixie force (full range)"},
    "attack.opt_locks": {"fi": "Ohita WPS-lukot", "en": "Ignore WPS locks"},
    "attack.opt_autolist": {"fi": "Lisää onnistuneet verkot vuln-listalle", "en": "Add cracked APs to vuln list"},
    "attack.opt_detailed": {"fi": "Yksityiskohtainen raportti", "en": "Detailed report"},
    "attack.opt_legacy": {"fi": "Kirjoita myös legacy stored.txt/csv", "en": "Also write legacy stored.txt/csv"},
    "attack.delay": {"fi": "Viive PIN-yritysten välillä (s)", "en": "Delay between PIN attempts (s)"},
    "attack.lock_delay": {"fi": "Odotus WPS-lukon jälkeen (s)", "en": "Wait after WPS lock (s)"},
    "attack.max_attempts": {"fi": "Max PIN-yrityksiä (0 = rajaton)", "en": "Max PIN attempts (0 = unlimited)"},
    "attack.m57": {"fi": "M5/M7-vastausaika (s)", "en": "M5/M7 response timeout (s)"},
    "attack.extra": {"fi": "Lisäargumentit (edistynyt)", "en": "Extra arguments (advanced)"},
    "attack.command": {"fi": "Komento", "en": "Command"},
    "attack.running": {"fi": "Ajetaan natiivia WPS-taustaa (wpa_supplicant)...", "en": "Running the native WPS backend (wpa_supplicant)..."},
    "attack.success": {"fi": "WPS avattu.", "en": "WPS cracked."},
    "attack.pin": {"fi": "WPS PIN", "en": "WPS PIN"},
    "attack.psk": {"fi": "WiFi-salasana (PSK)", "en": "WiFi passphrase (PSK)"},
    "attack.report_saved": {"fi": "Raportti: {path}", "en": "Report: {path}"},
    "attack.failed": {"fi": "Ajo epäonnistui.", "en": "Run failed."},
    "attack.resume_unsupported": {"fi": "Natiivi tausta ei tue jatkamista. Käytä PIN- tai PBC-yritystä.", "en": "The native backend has no resumable sessions. Use a PIN or PBC attempt."},
    "attack.pixie_hint": {"fi": "Pixie Dust tarvitsee pixiewpsin. Asenna: pkg install pixiewps. Jos se ei toimi, kokeile PINiä tai PBC:tä.", "en": "Pixie Dust needs pixiewps. Install: pkg install pixiewps. If it fails, try PIN or PBC."},
    "attack.interrupted": {"fi": "Keskeytetty.", "en": "Interrupted."},
    "attack.no_engine": {
        "fi": "WPS-tausta ei ole valmis. Aja: wifiatk doctor --fix",
        "en": "WPS backend is not ready. Run: wifiatk doctor --fix",
    },
    "attack.root_hint": {
        "fi": "Vinkki: aja rootina: wifiatk root attack ...",
        "en": "Hint: run as root: wifiatk root attack ...",
    },
    "attack.log_saved": {"fi": "Loki: {path}", "en": "Log: {path}"},
    "attack.report_hint": {"fi": "Raportit: wifiatk reports", "en": "Reports: wifiatk reports"},

    # Sessions / reports
    "sessions.title": {"fi": "Tallennetut istunnot", "en": "Saved sessions"},
    "sessions.empty": {"fi": "Ei tallennettuja istuntoja.", "en": "No saved sessions."},
    "sessions.col_bssid": {"fi": "BSSID", "en": "BSSID"},
    "sessions.col_attempts": {"fi": "Yritykset", "en": "Attempts"},
    "sessions.col_updated": {"fi": "Päivitetty", "en": "Updated"},
    "sessions.resume": {"fi": "Jatka istuntoa", "en": "Resume session"},
    "reports.title": {"fi": "Raportit ja tulokset", "en": "Reports and results"},
    "reports.empty": {"fi": "Ei raportteja. Aja hyökkäys --report-lipulla.", "en": "No reports yet. Run an attack with --report."},
    "reports.col_file": {"fi": "Tiedosto", "en": "File"},
    "reports.col_size": {"fi": "Koko", "en": "Size"},
    "reports.col_date": {"fi": "Päivä", "en": "Date"},
    "reports.col_path": {"fi": "Polku", "en": "Path"},
    "reports.cracked": {"fi": "Murretut verkot", "en": "Cracked networks"},
    "reports.col_ssid": {"fi": "SSID", "en": "SSID"},
    "reports.col_pin": {"fi": "WPS PIN", "en": "WPS PIN"},
    "reports.col_psk": {"fi": "WPA PSK", "en": "WPA PSK"},
    "reports.open": {"fi": "Avaa uusin raportti", "en": "Open latest report"},
    "reports.opened": {"fi": "Avataan: {path}", "en": "Opening: {path}"},
    "reports.not_found": {"fi": "Tiedostoa ei löytynyt.", "en": "File not found."},

    # Doctor
    "doctor.title": {"fi": "Ympäristön tarkistus", "en": "Environment check"},
    "doctor.summary": {"fi": "{ok} OK, {warn} huomautusta, {fail} virhettä", "en": "{ok} OK, {warn} warnings, {fail} errors"},
    "doctor.root_ok": {"fi": "Root-oikeus käytettävissä", "en": "Root access available"},
    "doctor.root_missing": {"fi": "Root puuttuu. Asenna Magisk/KernelSU ja salli Termux.", "en": "No root. Install Magisk/KernelSU and grant Termux access."},
    "doctor.su_missing": {"fi": "su-binääriä ei löytynyt. Kokeile: wifiatk doctor --fix", "en": "No su binary found. Try: wifiatk doctor --fix"},
    "doctor.engine_ok": {"fi": "WPS-tausta löytyi: {path}", "en": "WPS backend found: {path}"},
    "doctor.engine_missing": {"fi": "WPS-taustaa ei löytynyt.", "en": "WPS backend not found."},
    "doctor.python_ok": {"fi": "Yhteensopiva Python: {version}", "en": "Compatible Python: {version}"},
    "doctor.python_bad": {
        "fi": "WPS-tausta tarvitsee wpa-supplicantin. Aja: wifiatk doctor --fix",
        "en": "The WPS backend needs wpa-supplicant. Run: wifiatk doctor --fix",
    },
    "doctor.iface_ok": {"fi": "Langaton liittymä: {iface}", "en": "Wireless interface: {iface}"},
    "doctor.iface_missing": {"fi": "Ei langatonta liittymää. Kytke WiFi päälle.", "en": "No wireless interface. Turn WiFi on."},
    "doctor.tools_missing": {"fi": "Puuttuvat työkalut: {tools}", "en": "Missing tools: {tools}"},
    "doctor.rfkill_blocked": {"fi": "WiFi on rfkill-estetty. Aja: rfkill unblock wifi", "en": "WiFi is rfkill-blocked. Run: rfkill unblock wifi"},
    "doctor.wpa_running": {
        "fi": "wpa_supplicant on käynnissä. Natiivi tausta käyttää sitä.",
        "en": "wpa_supplicant is running. The native backend uses it.",
    },
    "doctor.fix_dirs": {"fi": "Luodaan tarvittavat hakemistot.", "en": "Creating required directories."},
    "doctor.fix_done": {"fi": "Korjaukset valmiit.", "en": "Fixes applied."},
    "doctor.fix_prompt": {"fi": "Asennetaanko turvalliset korjaukset nyt?", "en": "Apply safe fixes now?"},
    "doctor.install_prompt": {
        "fi": "Asennetaanko puuttuvat paketit nyt? ({packages})",
        "en": "Install missing packages now? ({packages})",
    },
    "doctor.suggest": {"fi": "Ehdotus", "en": "Suggestion"},
    "doctor.install_hint": {
        "fi": "Korjaa puuttuvat: wifiatk doctor --fix (asentaa työkalut)",
        "en": "Fix missing pieces: wifiatk doctor --fix (installs tools)",
    },

    # Help
    "help.title": {"fi": "Ohjeet", "en": "Help"},
    "help.pick": {"fi": "Valitse osio", "en": "Pick a section"},
    "help.all": {"fi": "Näytä koko opas", "en": "Show the full guide"},
    "help.page": {"fi": "Sivu {page}/{pages}", "en": "Page {page}/{pages}"},
    "help.next": {"fi": "Enter = seuraava, q = lopeta", "en": "Enter = next, q = quit"},
    "help.saved": {"fi": "Ohje tallennettu: {path}", "en": "Guide saved: {path}"},

    # Settings
    "settings.title": {"fi": "Asetukset", "en": "Settings"},
    "settings.lang": {"fi": "Vaihda kieli (fi/en)", "en": "Change language (fi/en)"},
    "settings.iface": {"fi": "Aseta oletusliittymä", "en": "Set default interface"},
    "settings.engine": {"fi": "WPS-tausta: tila", "en": "WPS backend: status"},
    "settings.show": {"fi": "Näytä asetukset", "en": "Show settings"},
    "settings.saved": {"fi": "Asetukset tallennettu.", "en": "Settings saved."},
    "settings.config_path": {"fi": "Asetustiedosto: {path}", "en": "Config file: {path}"},
    "settings.reset_terms": {"fi": "Nollaa käyttoehtojen hyväksyntä", "en": "Reset terms acceptance"},

    # Web
    "web.title": {"fi": "Web-käyttöliittymä", "en": "Web dashboard"},
    "web.starting": {"fi": "Käynnistetään web-käyttöliittymää...", "en": "Starting the web dashboard..."},
    "web.url": {"fi": "Avaa selaimessa: {url}", "en": "Open in your browser: {url}"},
    "web.local_only": {
        "fi": "Turvallisuus: palvelin kuuntelee vain localhostissa. Avaa vain omalla laitteella.",
        "en": "Security: the server listens on localhost only. Open it on your own device.",
    },
    "web.remote_warning": {
        "fi": "VAROITUS: --host 0.0.0.0 avaa hallinnan verkkoon. Käytä vain luotetussa verkossa.",
        "en": "WARNING: --host 0.0.0.0 exposes the console to the network. Use only on a trusted network.",
    },
    "web.stopped": {"fi": "Web-palvelin pysäytetty.", "en": "Web server stopped."},
    "web.token_hint": {
        "fi": "Linkki sisältää kertakäyttöisen tokenin. Älä jaa linkkiä.",
        "en": "The link contains a session token. Do not share it.",
    },
    "web.demo_note": {
        "fi": "DEMO: käyttöliittymä toimii esimerkkidatalla ilman rootia.",
        "en": "DEMO: the UI runs on sample data without root.",
    },

    # Engine
    "engine.title": {"fi": "WPS-tausta", "en": "WPS backend"},
    "engine.path": {"fi": "Tausta", "en": "Backend"},
    "engine.python": {"fi": "Python", "en": "Python"},
    "engine.python_version": {"fi": "Python-versio", "en": "Python version"},
    "engine.version": {"fi": "Komennot", "en": "Commands"},
    "engine.probe_ok": {"fi": "WPS-tausta on valmis.", "en": "WPS backend is ready."},
    "engine.probe_fail": {"fi": "WPS-tausta ei ole valmis: {error}", "en": "WPS backend is not ready: {error}"},
    "engine.not_found": {"fi": "WPS-taustaa ei löytynyt.", "en": "WPS backend not found."},
    "engine.override_hint": {
        "fi": "Voit asettaa control-socketin: wifiatk config --wpa-ctrl /polku",
        "en": "You can set the control socket: wifiatk config --wpa-ctrl /path",
    },

    # About
    "about.title": {"fi": "Tietoja", "en": "About"},
    "about.body": {
        "fi": (
            "WifiATK {version}\n"
            "Natiivi WPS-taustana wpa_supplicant.\n"
            "WifiATK on itsenäinen projekti.\n\n"
            "Tarkoitus: omien verkkojen WPS-auditointi. Ei muuhun käyttöön."
        ),
        "en": (
            "WifiATK {version}\n"
            "Native WPS backend on top of wpa_supplicant.\n"
            "WifiATK is an independent project.\n\n"
            "Purpose: WPS auditing of your own networks. No other use."
        ),
    },
    "about.upstream": {"fi": "wpa_supplicant: https://w1.fi/wpa_supplicant/", "en": "wpa_supplicant: https://w1.fi/wpa_supplicant/"},
    "about.license": {"fi": "Lisenssi: MIT", "en": "License: MIT"},

    # Update
    "root.title": {"fi": "Root-tila", "en": "Root mode"},
    "root.already": {"fi": "Olet jo root.", "en": "You are already root."},
    "root.starting": {"fi": "Pyydetään root-oikeutta...", "en": "Requesting root..."},
    "root.missing": {
        "fi": "Root-työkalua (su/sudo) ei löytynyt. Asenna Magisk/KernelSU.",
        "en": "No root helper (su/sudo) found. Install Magisk/KernelSU.",
    },
    "update.title": {"fi": "Päivitys", "en": "Update"},
    "update.not_repo": {"fi": "Tämä asennus ei ole git-repo. Päivitä asentamalla uudelleen.", "en": "This install is not a git repo. Reinstall to update."},
    "update.done": {"fi": "Päivitys valmis.", "en": "Update complete."},
    "update.failed": {"fi": "Päivitys epäonnistui: {error}", "en": "Update failed: {error}"},
    "update.checking": {"fi": "Tarkistetaan päivityksiä...", "en": "Checking for updates..."},

    # Errors
    "error.generic": {"fi": "Virhe: {error}", "en": "Error: {error}"},
    "error.permission": {"fi": "Lupa evätty. Tarvitset root-oikeuden.", "en": "Permission denied. Root is required."},
    "error.timeout": {"fi": "Aikakatkaisu.", "en": "Timed out."},
    "error.engine_python": {
        "fi": "WPS-tausta ei ole valmis. Aja: wifiatk doctor --fix",
        "en": "The WPS backend is not ready. Run: wifiatk doctor --fix",
    },
}


def normalize_lang(value):
    if not value:
        return None
    value = value.strip().lower()
    if value.startswith("fi"):
        return "fi"
    if value.startswith("en"):
        return "en"
    return None


def detect_lang(configured=None):
    for candidate in (
        configured,
        os.environ.get("WIFIATK_LANG"),
        os.environ.get("LC_ALL"),
        os.environ.get("LC_MESSAGES"),
        os.environ.get("LANG"),
    ):
        lang = normalize_lang(candidate)
        if lang:
            return lang
    return DEFAULT_LANG


def translate(key, lang="en", **kwargs):
    entry = STRINGS.get(key)
    if not entry:
        return key
    text = entry.get(lang) or entry.get(DEFAULT_LANG) or key
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            return text
    return text
