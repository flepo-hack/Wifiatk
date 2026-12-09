"""Built-in help content shown by ``wifiatk help`` and the web dashboard."""

SECTIONS = [
    {
        "id": "intro",
        "title": {"fi": "Mikä WifiATK on?", "en": "What is WifiATK?"},
        "body": {
            "fi": """WifiATK on Termuxissa toimiva WPS-auditointikonsoli. Se skannaa
verkot, suodattaa WPS-verkot ja tekee oikeita WPS-yrityksiä
wpa_supplicantin kautta.

WifiATK ei käytä WiFuX-moottoria. Natiivi tausta kutsuu wpa_cli-komentoja
wps_pin ja wps_pbc. Jokainen yritys on oikea radio-operaatio.

Käytä vain verkkoihin, jotka omistat tai joiden testaamiseen sinulla on
kirjallinen lupa. Luvaton käyttö on rikos.""",
            "en": """WifiATK is a WPS audit console for Termux. It scans networks,
filters WPS-enabled targets and performs real WPS attempts through
wpa_supplicant.

WifiATK does not use the WiFuX engine. The native backend calls the
wpa_cli wps_pin and wps_pbc commands. Every attempt is a real radio
operation.

Only use it on networks you own or have written permission to test.
Unauthorized use is a crime.""",
        },
    },
    {
        "id": "install",
        "title": {"fi": "Asennus", "en": "Installation"},
        "body": {
            "fi": """Nopea asennus:

  curl -sLo installer.sh https://raw.githubusercontent.com/flepo-hack/Wifiatk/main/installer.sh
  bash installer.sh

Manuaalinen asennus:

  pkg update && pkg upgrade -y
  pkg install -y root-repo
  pkg update -y
  pkg install -y git python iw wpa-supplicant pixiewps
  git clone https://github.com/flepo-hack/Wifiatk
  cd Wifiatk
  bash install.sh

Päivitys:

  wifiatk update

Poisto:

  bash uninstall.sh""",
            "en": """One-command install:

  curl -sLo installer.sh https://raw.githubusercontent.com/flepo-hack/Wifiatk/main/installer.sh
  bash installer.sh

Manual install:

  pkg update && pkg upgrade -y
  pkg install -y root-repo
  pkg update -y
  pkg install -y git python iw wpa-supplicant pixiewps
  git clone https://github.com/flepo-hack/Wifiatk
  cd Wifiatk
  bash install.sh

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
  - wpa_supplicant ja wpa_cli
  - iw tai iwlist skannausta varten
  - wlan0-liittymän

Tarkista root:

  su -c id

Tarkista ympäristö:

  wifiatk doctor

Asenna puuttuvat:

  wifiatk doctor --fix

Python 3.14:ää ei enää tarvita. WifiATK käyttää wpa_supplicantia.""",
            "en": """You need:

  - A rooted Android device (Magisk or KernelSU)
  - Termux from F-Droid (not the Play Store build)
  - wpa_supplicant and wpa_cli
  - iw or iwlist for scanning
  - a wlan0 interface

Check root:

  su -c id

Check the environment:

  wifiatk doctor

Install missing pieces:

  wifiatk doctor --fix

Python 3.14 is no longer needed. WifiATK uses wpa_supplicant.""",
        },
    },
    {
        "id": "interface",
        "title": {"fi": "Liittymä: wlan0 vai p2p0?", "en": "Interface: wlan0 or p2p0?"},
        "body": {
            "fi": """Android näyttää usein kaksi liittymää: wlan0 ja p2p0. p2p0 on
P2P-liittymä, ei pää-WiFi. WifiATK valitsee wlan0:n automaattisesti.

Pakota liittymä:

  wifiatk config --iface wlan0
  wifiatk scan --iface wlan0

Tarkista liittymät:

  iw dev

Jos skannaus ei löydä WPS-verkkoja, tallenna raakatuloste:

  wifiatk scan --iface wlan0 --debug

Tiedosto tallentuu:

  ~/.local/share/wifiatk/logs/scan-*.txt""",
            "en": """Android often exposes two interfaces: wlan0 and p2p0. p2p0 is a
P2P interface, not the main WiFi. WifiATK picks wlan0 automatically.

Force the interface:

  wifiatk config --iface wlan0
  wifiatk scan --iface wlan0

List interfaces:

  iw dev

If a scan finds no WPS networks, save the raw output:

  wifiatk scan --iface wlan0 --debug

The file is saved under:

  ~/.local/share/wifiatk/logs/scan-*.txt""",
        },
    },
    {
        "id": "scan",
        "title": {"fi": "Skannaus", "en": "Scanning"},
        "body": {
            "fi": """Skannaa:

  wifiatk scan

Vain WPS-verkot:

  wifiatk scan --json | python3 -c 'import json,sys; print([n["ssid"] for n in json.load(sys.stdin)["networks"] if n["wps"]])'

Skannaus käyttää iw:tä ja varalla iwlistiä. Jos verkkoja löytyy mutta
WPS puuttuu, reitittimen WPS on pois päältä tai se ei mainosta sitä.""",
            "en": """Scan:

  wifiatk scan

Only WPS networks:

  wifiatk scan --json | python3 -c 'import json,sys; print([n["ssid"] for n in json.load(sys.stdin)["networks"] if n["wps"]])'

Scanning uses iw and falls back to iwlist. If networks are found but
WPS is missing, the router has WPS off or does not advertise it.""",
        },
    },
    {
        "id": "modes",
        "title": {"fi": "Hyökkäystavat", "en": "Attack modes"},
        "body": {
            "fi": """1. PIN-yritys (natiivi)

   Kokeilee oletus-PINejä ja BSSID-pohjaisia PINejä wpa_cli-komennolla
   wps_pin. Tämä on oikea online-yritys. Väärä PIN voi kuluttaa
   reitittimen lukituskiintiötä.

2. PBC / painonappi

   Lähettää wps_pbc-komennon. Paina reitittimen WPS-painiketta, kun
   WifiATK pyytää. Tämä on nopein tapa, jos reitittimessä on painike.

3. Pixie Dust (natiivi)

   Lukee WPS-kättelyn wpa_supplicantin debug-lokista ja ratkaisee PINin
   pixiewpsillä. Ei vaadi monitor-tilaa eikä reaveria.

4. Auto

   Kokeilee oletus-PINejä kaikkiin löytyneisiin WPS-verkkoihin.

WPS-lukitus: jos reititin lukittuu, odota tai käynnistä se uudelleen.
Älä yritä ohittaa lukkoa.

--force-wps yrittää WPS-komentoja myös, jos beaconissa ei näy WPS-lippua.
Se auttaa vain piilotetun WPS:n kanssa. Jos WPS on oikeasti pois päältä,
WPS-hyökkäystä ei ole olemassa.""",
            "en": """1. PIN attempt (native)

   Tries default PINs and BSSID-derived PINs with the wpa_cli wps_pin
   command. This is a real online attempt. A wrong PIN can consume the
   router's lockout budget.

2. PBC / push button

   Sends wps_pbc. Press the router's WPS button when WifiATK asks. This
   is the fastest path when the router has a button.

3. Pixie Dust (native)

   Reads the WPS exchange from wpa_supplicant debug output and recovers the
   PIN with pixiewps. No monitor mode and no reaver.

4. Auto

   Tries default PINs on every WPS network found.

WPS lockout: if the router locks, wait or power-cycle it. Do not try to
bypass the lock.

--force-wps tries WPS commands even when the beacon does not show the WPS
flag. This only helps with hidden WPS. If WPS is really disabled, there is
no WPS attack.""",
        },
    },
    {
        "id": "guided",
        "title": {"fi": "Ohjattu aloitus", "en": "Guided start"},
        "body": {
            "fi": """Ohjattu aloitus tekee samat vaiheet kuin valikko:

  1. Tarkistaa ympäristön
  2. Skannaa verkot
  3. Näyttää vain WPS-verkot
  4. Kysyy hyökkäystavan
  5. Vahvistaa luvan (OWN)
  6. Ajaa natiivin WPS-yrityksen
  7. Tallentaa raportin onnistuessa

Käynnistä:

  wifiatk guided

tai valikosta:

  wifiatk""",
            "en": """Guided start does the same steps as the menu:

  1. Checks the environment
  2. Scans networks
  3. Shows only WPS networks
  4. Asks for the attack mode
  5. Confirms authorization (OWN)
  6. Runs the native WPS attempt
  7. Saves a report on success

Start it:

  wifiatk guided

or from the menu:

  wifiatk""",
        },
    },
    {
        "id": "sessions",
        "title": {"fi": "Raportit", "en": "Reports"},
        "body": {
            "fi": """Onnistuneet tulokset tallennetaan:

  ~/.local/share/wifiatk/reports/

Tiedostot:

  wifiatk-*.json   JSON-raportti
  wifiatk-*.html   HTML-raportti (jos valittu)
  cracked.json     onnistuneet PINit ja PSK:t

Listaa:

  wifiatk reports
  wifiatk reports --cracked

Natiivi tausta ei tallenna keskeytyviä istuntoja, joten resume-komentoa
ei tarvita.""",
            "en": """Successful results are stored in:

  ~/.local/share/wifiatk/reports/

Files:

  wifiatk-*.json   JSON report
  wifiatk-*.html   HTML report (if selected)
  cracked.json     cracked PINs and PSKs

List them:

  wifiatk reports
  wifiatk reports --cracked

The native backend does not save resumable sessions, so there is no
resume command.""",
        },
    },
    {
        "id": "web",
        "title": {"fi": "Web-käyttöliittymä", "en": "Web dashboard"},
        "body": {
            "fi": """Käynnistä web-käyttöliittymä:

  wifiatk web

Avaa tulostettu osoite, jossa on token. Älä jaa osoitetta.

Demo-tila:

  wifiatk web --demo

Demo ei käytä radiota. Oikea hyökkäys vaatii rootin ja luvan.""",
            "en": """Start the web dashboard:

  wifiatk web

Open the printed URL with the token. Do not share the URL.

Demo mode:

  wifiatk web --demo

Demo does not use the radio. A real attack needs root and authorization.""",
        },
    },
    {
        "id": "troubleshooting",
        "title": {"fi": "Vianmääritys", "en": "Troubleshooting"},
        "body": {
            "fi": """Ei WPS-verkkoja:

  - Tarkista, että WPS on päällä reitittimessä.
  - Varmista liittymä: iw dev
  - Pakota wlan0: wifiatk scan --iface wlan0 --debug
  - Katso raakatuloste: grep -i WPS ~/.local/share/wifiatk/logs/scan-*.txt

WPS-tausta ei valmis:

  wifiatk doctor --fix
  pkg install wpa-supplicant

wpa_cli ei löydä control-socketia:

  wifiatk config --wpa-ctrl /polku/sockets
  wifiatk doctor

Pixie Dust ei toimi:

  - Asenna pixiewps: pkg install pixiewps
  - Tarkista adapteri: wifiatk adapters
  - Natiivi Pixie ei vaadi monitor-tilaa.
  - reaver/bully vaativat monitor-tilan; sisäinen wlan0 ei yleensä tue sitä.
  - Jos pixiewps ei löydä PINiä, kohde ei ole Pixie-vulnerable.""",
            "en": """No WPS networks:

  - Check that WPS is enabled on the router.
  - Verify the interface: iw dev
  - Force wlan0: wifiatk scan --iface wlan0 --debug
  - Inspect the raw output: grep -i WPS ~/.local/share/wifiatk/logs/scan-*.txt

WPS backend not ready:

  wifiatk doctor --fix
  pkg install wpa-supplicant

wpa_cli cannot find a control socket:

  wifiatk config --wpa-ctrl /path/sockets
  wifiatk doctor

Pixie Dust does not work:

  - Install pixiewps: pkg install pixiewps
  - Check the adapter: wifiatk adapters
  - Native Pixie needs no monitor mode.
  - reaver/bully need monitor mode; internal wlan0 normally cannot do it.
  - If pixiewps finds no PIN, the AP is not Pixie-vulnerable.""",
        },
    },
    {
        "id": "safety",
        "title": {"fi": "Turvallinen käyttö", "en": "Safe use"},
        "body": {
            "fi": """WifiATK on tarkoitettu omien tai luvallisten verkkojen
WPS-asetusten auditointiin.

Älä:

  - hyökkää verkkoihin ilman lupaa
  - käytä tätä naapureiden, yritysten tai julkisten verkkojen testaamiseen
  - ohita WPS-lukkoja tai reitittimen suojauksia

Luvaton verkkoon tunkeutuminen on rikos. Tekijä vastaa käytöksestään.""",
            "en": """WifiATK is for auditing WPS settings on networks you own or are
authorized to test.

Do not:

  - attack networks without permission
  - use it against neighbours, businesses or public networks
  - bypass WPS locks or router protections

Unauthorized access is a crime. You are responsible for your actions.""",
        },
    },
    {
        "id": "commands",
        "title": {"fi": "Komennot", "en": "Commands"},
        "body": {
            "fi": """  wifiatk                 valikko
  wifiatk guided          ohjattu aloitus
  wifiatk scan            skannaa verkot
  wifiatk scan --debug    tallenna raakatuloste
  wifiatk attack          hyökkää valittuun verkkoon
  wifiatk auto            kokeile kaikki WPS-verkot
  wifiatk reports         listaa raportit
  wifiatk adapters        liittymät ja monitor-tuki
  wifiatk methods         hyökkäystapojen matriisi
  wifiatk audit           WPS-audit: Pixie + PIN
  wifiatk doctor          tarkista ympäristö
  wifiatk doctor --fix    asenna puuttuvat
  wifiatk web             web-käyttöliittymä
  wifiatk engine          WPS-taustan tila
  wifiatk config          asetukset
  wifiatk update          päivitä
  wifiatk root            aja rootina""",
            "en": """  wifiatk                 menu
  wifiatk guided          guided start
  wifiatk scan            scan networks
  wifiatk scan --debug    save raw scan output
  wifiatk attack          attack the selected network
  wifiatk auto            try every WPS network
  wifiatk reports         list reports
  wifiatk adapters        interfaces and monitor support
  wifiatk methods         attack-method matrix
  wifiatk audit           WPS audit: Pixie + PIN
  wifiatk doctor          check the environment
  wifiatk doctor --fix    install missing pieces
  wifiatk web             web dashboard
  wifiatk engine          WPS backend status
  wifiatk config          settings
  wifiatk update          update
  wifiatk root            run as root""",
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
