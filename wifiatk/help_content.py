"""Built-in help content shown by ``wifiatk help`` and the web dashboard."""

SECTIONS = [
    {
        "id": "intro",
        "title": {"fi": "Mikä WifiATK on?", "en": "What is WifiATK?"},
        "body": {
            "fi": """WifiATK on Termuxissa toimiva käyttöliittymä WiFuX-moottorille.
Se tekee WPS-auditoinnista selkeämpää: skannaa verkot, valitse kohde
numerolla, valitse hyökkäystapa ja aja. Kaikki komennot ovat näkyvissä.

WifiATK ei ole uusi hyökkäysmoottori. Se kutsuu vendor/wifux/main.py-
tiedostoa, joka on WiFuX v2.0 (msrofficial/WiFuX, MIT).

Käytä vain verkkoihin, jotka omistat tai joiden testaamiseen sinulla on
kirjallinen lupa. Luvaton käyttö on rikos.""",
            "en": """WifiATK is a Termux front-end for the WiFuX engine.
It makes WPS auditing clearer: scan networks, pick a target by number,
choose an attack mode and run. Every command is visible.

WifiATK is not a new attack engine. It calls vendor/wifux/main.py,
which is WiFuX v2.0 (msrofficial/WiFuX, MIT).

Only use it on networks you own or have written permission to test.
Unauthorized use is a crime.""",
        },
    },
    {
        "id": "install",
        "title": {"fi": "Asennus", "en": "Installation"},
        "body": {
            "fi": """Nopea asennus yhdellä komennolla:

  curl -sLo installer.sh https://raw.githubusercontent.com/flepo-hack/Wifiatk/main/installer.sh
  bash installer.sh

Manuaalinen asennus:

  pkg update && pkg upgrade -y
  pkg install root-repo git python iw wpa-supplicant pixiewps -y
  git clone https://github.com/flepo-hack/Wifiatk
  cd Wifiatk
  bash install.sh

Asennuksen jälkeen komento on käytettävissä mistä tahansa:

  wifiatk

Päivitys:

  wifiatk update

Poisto:

  bash uninstall.sh""",
            "en": """One-command install:

  curl -sLo installer.sh https://raw.githubusercontent.com/flepo-hack/Wifiatk/main/installer.sh
  bash installer.sh

Manual install:

  pkg update && pkg upgrade -y
  pkg install root-repo git python iw wpa-supplicant pixiewps -y
  git clone https://github.com/flepo-hack/Wifiatk
  cd Wifiatk
  bash install.sh

After installation the command works from any directory:

  wifiatk

Update:

  wifiatk update

Uninstall:

  bash uninstall.sh""",
        },
    },
    {
        "id": "requirements",
        "title": {"fi": "Vaatimukset ja root", "en": "Requirements and root"},
        "body": {
            "fi": """Tarvitset:

  - Android-laitteen, jossa on root (Magisk tai KernelSU)
  - Termux F-Droidista (ei Play Store -versiota)
  - Wi-Fi-sovittimen, jonka wlan0 toimii
  - Python 3.14 (WiFuX-moottorin marshal-muoto vaatii sen)

Tarkista root:

  su -c id

Jos root puuttuu, WifiATK näyttää ohjeen. Älä yritä kiertää rootin
puuttumista. WiFuX tarvitsee sen wpa_supplicantin ja wlan0:n hallintaan.

Tarkista ympäristö:

  wifiatk doctor

Python 3.14:n asennus Termuxissa:

  pkg install python

Jos Termuxin python on vanhempi, asenna uv ja sillä Python 3.14:

  pkg install uv
  uv python install 3.14

Kerro WifiATK:lle käytettävä Python:

  wifiatk config --python $(uv python find 3.14)""",
            "en": """You need:

  - A rooted Android device (Magisk or KernelSU)
  - Termux from F-Droid (not the Play Store build)
  - A Wi-Fi adapter that exposes wlan0
  - Python 3.14 (the WiFuX engine's marshal format needs it)

Check root:

  su -c id

If root is missing, WifiATK shows guidance. Do not try to bypass the
root requirement. WiFuX needs it to control wpa_supplicant and wlan0.

Check the environment:

  wifiatk doctor

Install Python 3.14 in Termux:

  pkg install python

If Termux ships an older Python, install uv and use it:

  pkg install uv
  uv python install 3.14

Tell WifiATK which Python to use:

  wifiatk config --python $(uv python find 3.14)""",
        },
    },
    {
        "id": "interface",
        "title": {"fi": "Verkkoliittymän löytäminen", "en": "Finding your interface"},
        "body": {
            "fi": """Yleisin liittymä on wlan0. Tarkista:

  ip link show
  iw dev

WifiATK löytää langattomat liittymät automaattisesti. Jos niitä on
useita, valitse oikea asetuksista:

  wifiatk config --iface wlan1

Vinkit:

  - Kytke puhelimen WiFi pois päältä ennen ajoa, jos WiFuX valittaa
    "Device or resource busy".
  - Kytke mobiil hotspot päälle estääksesi Androidin puuttumisen.
  - Poista GPS/Location käytöstä, jos skannaus ei löydä verkkoja.
  - Jos wpa_supplicant kaatuu: pkill wpa_supplicant ja yritä uudelleen.""",
            "en": """The usual interface is wlan0. Check:

  ip link show
  iw dev

WifiATK discovers wireless interfaces automatically. If there are
several, choose the right one in settings:

  wifiatk config --iface wlan1

Tips:

  - Turn the phone's WiFi off before running if WiFuX reports
    "Device or resource busy".
  - Turn on the mobile hotspot to stop Android from touching wlan0.
  - Disable GPS/Location if scans find no networks.
  - If wpa_supplicant crashes: pkill wpa_supplicant and retry.""",
        },
    },
    {
        "id": "scan",
        "title": {"fi": "Skannaus", "en": "Scanning"},
        "body": {
            "fi": """Skannaa lähellä olevat verkot:

  wifiatk scan

Tuloksessa näkyvät SSID, BSSID, kanava, signaali, WPS-tila ja lukko.
Valitse kohde numerolla interaktiivisessa tilassa.

JSON tuloste (esim. skripteille):

  wifiatk scan --json

Ilman rootia voit kokeilla käyttöliittymää esimerkkidatalla:

  wifiatk scan --demo
  wifiatk web --demo

Skannaus käyttää iw-työkalua ja varalla iwlistiä. Jos molemmat
puuttuvat:

  pkg install iw""",
            "en": """Scan nearby networks:

  wifiatk scan

Results show SSID, BSSID, channel, signal, WPS state and lock.
Pick a target by number in interactive mode.

JSON output (for scripts):

  wifiatk scan --json

Without root you can try the UI with sample data:

  wifiatk scan --demo
  wifiatk web --demo

Scanning uses iw, with iwlist as a fallback. If both are missing:

  pkg install iw""",
        },
    },
    {
        "id": "modes",
        "title": {"fi": "Hyökkäystavat", "en": "Attack modes"},
        "body": {
            "fi": """Pixie Dust (-K)
  Nopein tapa. Yrittää ratkaista WPS-PINin. Aloita tästä.
  Toimii vain reitittimillä, joissa on tunnettu heikkous.

Bruteforce (-B)
  Kokeilee PIN-koodeja yksi kerrallaan. Hidas. Voi lukita reitittimen.
  Käytä vain omaan verkkoon ja harkiten.

PBC (--pbc)
  Push Button Connect. Vaatii reitittimen painonapin painamisen.
  Harvoin hyödyllinen auditointiin.

Auto (--auto)
  Käy läpi kaikki WPS-verkot kerran: Pixie, oletus-PINit ja ehdotetut
  PINit. Hyvä kun haluat nopean yleiskuvan omasta ympäristöstä.

Suositeltu järjestys:

  1. wifiatk scan
  2. Pixie Dust
  3. Jos ei onnistu, tarkista haavoittuvuus: --check-vuln
  4. Vasta sen jälkeen harkitse bruteforcea.""",
            "en": """Pixie Dust (-K)
  Fastest mode. Tries to recover the WPS PIN. Start here.
  Works only on routers with a known weakness.

Bruteforce (-B)
  Tries PINs one by one. Slow. Can lock the router.
  Use only on your own network and with care.

PBC (--pbc)
  Push Button Connect. Requires pressing the router button.
  Rarely useful for auditing.

Auto (--auto)
  Tries every WPS network once: Pixie, default PINs and suggested PINs.
  Good for a quick overview of your own environment.

Suggested order:

  1. wifiatk scan
  2. Pixie Dust
  3. If it fails, check vulnerability: --check-vuln
  4. Only then consider bruteforce.""",
        },
    },
    {
        "id": "guided",
        "title": {"fi": "Ohjattu aloitus", "en": "Guided start"},
        "body": {
            "fi": """Pelkkä komento:

  wifiatk

avaa valikon. Valitse 1 (Ohjattu aloitus). Se tekee järjestyksessä:

  1. Hyväksyy käyttöehdot (kerran)
  2. Tarkistaa rootin, työkalut ja liittymän
  3. Skannaa verkot
  4. Pyytää valitsemaan kohteen
  5. Pyytää valitsemaan hyökkäystavan
  6. Vahvistaa, että omistat verkon
  7. Ajaa WiFuX-moottorin ja näyttää tuloksen

Turvallinen dry-run näyttää komennon ilman ajoa:

  wifiatk attack --bssid AA:BB:CC:DD:EE:FF --mode pixie --dry-run

Automaatioon:

  wifiatk attack --iface wlan0 --bssid AA:BB:CC:DD:EE:FF --mode pixie --authorized --yes""",
            "en": """Just run:

  wifiatk

to open the menu. Pick 1 (Guided start). It does this in order:

  1. Accepts the terms (once)
  2. Checks root, tools and the interface
  3. Scans networks
  4. Asks you to pick a target
  5. Asks you to pick an attack mode
  6. Confirms that you own the network
  7. Runs the WiFuX engine and shows the result

A safe dry-run prints the command without running it:

  wifiatk attack --bssid AA:BB:CC:DD:EE:FF --mode pixie --dry-run

For automation:

  wifiatk attack --iface wlan0 --bssid AA:BB:CC:DD:EE:FF --mode pixie --authorized --yes""",
        },
    },
    {
        "id": "sessions",
        "title": {"fi": "Istunnot ja raportit", "en": "Sessions and reports"},
        "body": {
            "fi": """WiFuX tallentaa istunnot ja raportit kotihakemistoosi:

  ~/.WiFuX/sessions/
  ~/.WiFuX/reports/

WifiATK löytää ne automaattisesti:

  wifiatk sessions          # listaa istunnot
  wifiatk resume --bssid AA:BB:CC:DD:EE:FF
  wifiatk reports           # listaa raportit
  wifiatk reports --cracked # näytä murretut verkot
  wifiatk reports --open    # avaa uusin raportti

Raportin saa myös suoraan ajosta:

  wifiatk attack --bssid AA:BB:CC:DD:EE:FF --mode pixie --report

Tiedostot:

  stored_latest.json   viimeisimmät tulokset
  stored.csv / .txt    legacy-muoto
  wifux_report_*.html  HTML-raportti
  wifux_report_*.json  JSON-raportti""",
            "en": """WiFuX stores sessions and reports in your home directory:

  ~/.WiFuX/sessions/
  ~/.WiFuX/reports/

WifiATK finds them automatically:

  wifiatk sessions          # list sessions
  wifiatk resume --bssid AA:BB:CC:DD:EE:FF
  wifiatk reports           # list reports
  wifiatk reports --cracked # show cracked networks
  wifiatk reports --open    # open the latest report

Ask for a report directly from a run:

  wifiatk attack --bssid AA:BB:CC:DD:EE:FF --mode pixie --report

Files:

  stored_latest.json   latest results
  stored.csv / .txt    legacy format
  wifux_report_*.html  HTML report
  wifux_report_*.json  JSON report""",
        },
    },
    {
        "id": "web",
        "title": {"fi": "Web-käyttöliittymä", "en": "Web dashboard"},
        "body": {
            "fi": """Käynnistä paikallinen dashboard:

  wifiatk web

Se avaa osoitteen muodossa:

  http://127.0.0.1:8787/?token=...

Token suojaa API:n. Älä jaa linkkiä. Palvelin kuuntelee oletuksena
vain localhostissa. Samaan WiFi-verkkoon avaaminen vaatii erikseen:

  wifiatk web --host 0.0.0.0 --allow-remote

Sitä ei suositella. Käytä vain luotetussa verkossa.

Demo ilman rootia:

  wifiatk web --demo

Dashboardista voit skannata, valita kohteen, ajaa hyökkäyksen ja
seurata lokia reaaliajassa. Hyökkäys vaatii aina luvan vahvistamisen.""",
            "en": """Start the local dashboard:

  wifiatk web

It prints a URL like:

  http://127.0.0.1:8787/?token=...

The token protects the API. Do not share the link. The server listens
on localhost only by default. Exposing it to the LAN requires:

  wifiatk web --host 0.0.0.0 --allow-remote

This is not recommended. Use only on a trusted network.

Demo without root:

  wifiatk web --demo

From the dashboard you can scan, pick a target, run an attack and
watch the log live. The attack always requires authorization confirmation.""",
        },
    },
    {
        "id": "troubleshooting",
        "title": {"fi": "Vianetsintä", "en": "Troubleshooting"},
        "body": {
            "fi": """"Run it as root"
  Aja rootina: wifiatk root ... tai korjaa root: wifiatk doctor --fix

"no superuser binary detected"
  Asenna Magisk/KernelSU ja salli Termux. Kokeile myös WiFuX:n fix.sh:
  bash vendor/wifux/fix.sh

"Unable to up interface"
  Tarkista nimi: ip link show. Aseta se: wifiatk config --iface wlan1

"Device or resource busy (-16)"
  Kytke WiFi pois ja takaisin päälle. Käynnistä mobiili hotspot.

"wpa_supplicant failed"
  pkill wpa_supplicant ja yritä uudelleen.

"Ei WPS-verkkoja"
  Poista GPS/Location. Kytke WiFi pois/päälle. Siirry lähemmäs.

"bad marshal data"
  WiFuX-moottori tarvitsee Python 3.14:n. Tarkista: wifiatk doctor
  Asenna: pkg install python tai uv python install 3.14

Reititin lukittuu
  Odota lukon vanhenemista. Käytä --lock-delay 120 tai -L harkiten.

Kaikki lokit:
  ~/.local/share/wifiatk/logs/""",
            "en": """\"Run it as root\"
  Run as root: wifiatk root ... or repair root: wifiatk doctor --fix

\"no superuser binary detected\"
  Install Magisk/KernelSU and grant Termux access. Also try WiFuX fix.sh:
  bash vendor/wifux/fix.sh

\"Unable to up interface\"
  Check the name: ip link show. Set it: wifiatk config --iface wlan1

\"Device or resource busy (-16)\"
  Turn WiFi off and on again. Start the mobile hotspot.

\"wpa_supplicant failed\"
  pkill wpa_supplicant and retry.

\"No WPS networks\"
  Disable GPS/Location. Toggle WiFi. Move closer.

\"bad marshal data\"
  The WiFuX engine needs Python 3.14. Check: wifiatk doctor
  Install: pkg install python or uv python install 3.14

Router keeps locking
  Wait for the lock to expire. Use --lock-delay 120 or -L with care.

All logs:
  ~/.local/share/wifiatk/logs/""",
        },
    },
    {
        "id": "safety",
        "title": {"fi": "Turvallisuus ja laki", "en": "Safety and law"},
        "body": {
            "fi": """WifiATK on tarkoitettu omien verkkojen WPS-auditointiin.

Sallittua:
  - Oman reitittimen WPS-asetusten tarkistaminen
  - Verkko, jonka testaamiseen sinulla on kirjallinen lupa
  - Oppilaitoksen labra, jossa on lupa

Kiellettyä:
  - Naapurin, yrityksen tai julkisen verkon testaaminen ilman lupaa
  - Salasanojen kerääminen muiden käyttöön
  - Palvelun estäminen (DoS)

Luvaton verkkoon tunkeutuminen on rikos myös Suomessa
(rikoslaki 38 luku). Tekijä vastaa seurauksista.

WifiATK ei lähetä telemetriaa. Tulokset tallennetaan vain laitteellesi.""",
            "en": """WifiATK is for WPS auditing of your own networks.

Allowed:
  - Checking the WPS settings of your own router
  - A network you have written permission to test
  - A lab environment with permission

Not allowed:
  - Testing a neighbour's, company's or public network without permission
  - Collecting passwords for others to use
  - Denial of service

Unauthorized access to a network is a crime. You are responsible for
the consequences.

WifiATK sends no telemetry. Results stay on your device.""",
        },
    },
    {
        "id": "commands",
        "title": {"fi": "Komentoviitteet", "en": "Command reference"},
        "body": {
            "fi": """  wifiatk                         interaktiivinen valikko
  wifiatk root [komento]          aja rootina su/sudo:n kautta
  wifiatk guided                  ohjattu aloitus
  wifiatk scan [--json] [--demo]  skannaa verkot
  wifiatk attack --bssid MAC --mode pixie|brute|pbc|auto
  wifiatk auto                    automaattinen kiertue
  wifiatk sessions                listaa istunnot
  wifiatk resume --bssid MAC      jatka istuntoa
  wifiatk reports [--cracked] [--open]
  wifiatk doctor [--fix]          tarkista/ korjaa ympäristö
  wifiatk help [osio]             ohjeet
  wifiatk web [--demo] [--port N] web-dashboard
  wifiatk config [--show]         asetukset
  wifiatk engine                  moottorin tila
  wifiatk terms [--reset]         käyttöehdot
  wifiatk update                  päivitä
  wifiatk version                 versio
  wifiatk about                   tietoja

Hyökkäyksen lisävalinnat:

  --iface wlan0            liittymä
  --report                 HTML-raportti onnistumisesta
  --json-out FILE          JSON-tulos
  --csv-out FILE           CSV-tulos
  --log FILE               lokitiedosto
  --check-vuln             haavoittuvuustarkistus
  --signal-analysis        signaalianalyysi
  --mac-changer            vaihda MAC brute-forcessa
  --force                  Pixie force
  --ignore-locks           ohita WPS-lukot
  --delay N                viive PIN-yritysten välillä
  --lock-delay N           odotus lukon jälkeen
  --max-attempts N         PIN-yritysten yläraja
  --m57-timeout N          M5/M7-vastausaika
  --auto-signal DBM        auto-kiertueen signaaliraja
  --authorized             vahvista lupa (automaatio)
  --yes                    hyväksy käyttöehdot (automaatio)
  --dry-run                tulosta komento, älä aja""",
            "en": """  wifiatk                         interactive menu
  wifiatk root [command]          run as root through su/sudo
  wifiatk guided                  guided start
  wifiatk scan [--json] [--demo]  scan networks
  wifiatk attack --bssid MAC --mode pixie|brute|pbc|auto
  wifiatk auto                    automatic sweep
  wifiatk sessions                list sessions
  wifiatk resume --bssid MAC      resume a session
  wifiatk reports [--cracked] [--open]
  wifiatk doctor [--fix]          check / fix environment
  wifiatk help [section]          help
  wifiatk web [--demo] [--port N] web dashboard
  wifiatk config [--show]         settings
  wifiatk engine                  engine status
  wifiatk terms [--reset]         terms
  wifiatk update                  update
  wifiatk version                 version
  wifiatk about                   about

Extra attack options:

  --iface wlan0            interface
  --report                 HTML report on success
  --json-out FILE          JSON result
  --csv-out FILE           CSV result
  --log FILE               log file
  --check-vuln             vulnerability check
  --signal-analysis        signal analysis
  --mac-changer            change MAC in bruteforce
  --force                  Pixie force
  --ignore-locks           ignore WPS locks
  --delay N                delay between PIN attempts
  --lock-delay N           wait after a lock
  --max-attempts N         PIN attempt limit
  --m57-timeout N          M5/M7 response timeout
  --auto-signal DBM        auto sweep signal floor
  --authorized             confirm authorization (automation)
  --yes                    accept terms (automation)
  --dry-run                print the command, do not run""",
        },
    },
]


def section_ids():
    return [section["id"] for section in SECTIONS]


def get_section(section_id, lang="en"):
    for section in SECTIONS:
        if section["id"] == section_id:
            return {
                "id": section["id"],
                "title": section["title"].get(lang) or section["title"]["en"],
                "body": section["body"].get(lang) or section["body"]["en"],
            }
    return None


def get_sections(lang="en"):
    return [
        {
            "id": section["id"],
            "title": section["title"].get(lang) or section["title"]["en"],
        }
        for section in SECTIONS
    ]


def render_section(section_id, lang="en"):
    section = get_section(section_id, lang)
    if not section:
        return ""
    return "{}\n{}\n\n{}".format(section["title"], "=" * len(section["title"]), section["body"])


def render_all(lang="en"):
    parts = []
    for section in SECTIONS:
        parts.append(render_section(section["id"], lang))
    return "\n\n".join(parts)
