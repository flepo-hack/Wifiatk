"""Attack-method matrix for WifiATK.

Only WPS methods work on the internal Android Wi-Fi radio. PMKID, WPA
handshake, WPA3/SAE, WEP and evil-twin need monitor mode and packet
injection, which normally requires a USB adapter and external tools.
"""

from .system import interface_details, which

METHODS = (
    {
        "id": "wps-pixie",
        "name": "WPS Pixie Dust",
        "internal": True,
        "monitor": False,
        "tools": ("wpa_supplicant", "wpa_cli", "pixiewps"),
        "note": "wpa_supplicant WPS exchange + offline pixiewps",
    },
    {
        "id": "wps-pin",
        "name": "WPS PIN",
        "internal": True,
        "monitor": False,
        "tools": ("wpa_supplicant", "wpa_cli"),
        "note": "online wps_pin attempts; can trigger lockout",
    },
    {
        "id": "wps-pbc",
        "name": "WPS PBC",
        "internal": True,
        "monitor": False,
        "tools": ("wpa_supplicant", "wpa_cli"),
        "note": "requires the router's physical WPS button",
    },
    {
        "id": "wps-null",
        "name": "WPS NULL PIN",
        "internal": True,
        "monitor": False,
        "tools": ("wpa_supplicant", "wpa_cli"),
        "note": "tests the empty-PIN implementation bug",
    },
    {
        "id": "reaver",
        "name": "reaver / bully",
        "internal": False,
        "monitor": True,
        "tools": ("reaver", "wash", "pixiewps"),
        "note": "monitor mode + packet injection; not in Termux packages",
    },
    {
        "id": "pmkid",
        "name": "PMKID capture",
        "internal": False,
        "monitor": True,
        "tools": ("hcxdumptool", "hcxpcapngtool"),
        "note": "clientless WPA/WPA2 capture; USB monitor adapter",
    },
    {
        "id": "handshake",
        "name": "WPA handshake",
        "internal": False,
        "monitor": True,
        "tools": ("aircrack-ng", "tshark"),
        "note": "4-way handshake + offline wordlist; USB monitor adapter",
    },
    {
        "id": "wpa3",
        "name": "WPA3/SAE capture",
        "internal": False,
        "monitor": True,
        "tools": ("hcxdumptool", "hcxpcapngtool", "hashcat"),
        "note": "SAE/transition capture; USB monitor adapter",
    },
    {
        "id": "wep",
        "name": "WEP",
        "internal": False,
        "monitor": True,
        "tools": ("aircrack-ng",),
        "note": "legacy only; USB monitor adapter",
    },
    {
        "id": "evil-twin",
        "name": "Evil Twin",
        "internal": False,
        "monitor": True,
        "tools": ("hostapd", "dnsmasq"),
        "note": "rogue AP + captive portal; USB adapter and extra setup",
    },
)


def _present(tool):
    return bool(which(tool))


def method_rows():
    details = interface_details()
    monitor_capable = any(entry.get("monitor") for entry in details)
    monitor_ready = any(entry.get("type") == "monitor" for entry in details)
    rows = []
    for method in METHODS:
        missing = [tool for tool in method["tools"] if not _present(tool)]
        internal_ready = method["internal"] and not missing
        usb_ready = method["monitor"] and monitor_ready and not missing
        if internal_ready:
            status = "ready on internal wlan0"
        elif method["monitor"] and not monitor_capable:
            status = "needs a USB monitor-mode adapter"
        elif method["monitor"] and not monitor_ready:
            status = "monitor-capable; create a monitor interface"
        elif missing:
            status = "missing: " + ", ".join(missing)
        else:
            status = "ready on a USB monitor adapter"
        rows.append(
            {
                "id": method["id"],
                "name": method["name"],
                "internal": bool(internal_ready),
                "usb_monitor": bool(usb_ready),
                "monitor_supported": monitor_capable,
                "monitor_active": monitor_ready,
                "missing": missing,
                "status": status,
                "note": method["note"],
            }
        )
    return rows
