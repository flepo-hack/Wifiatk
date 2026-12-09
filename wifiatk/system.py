"""System discovery, root helpers and WPS scan parsing."""

import json
import os
import re
import shlex
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

WPA_CTRL_DIRS = (
    "/data/misc/wifi/sockets",
    "/data/vendor/wifi/wpa/sockets",
    "/data/vendor/wifi/sockets",
    "/data/vendor/wifi/wpa_supplicant",
    "/data/misc/wifi/wpa_supplicant",
    "/data/misc/apexdata/com.android.wifi/sockets",
    "/data/data/com.termux/files/usr/var/run/wpa_supplicant",
)

SU_PATHS = (
    "/system/bin/su",
    "/debug_ramdisk/su",
    "/system/xbin/su",
    "/sbin/su",
    "/su/bin/su",
    "/magisk/.core/bin/su",
)


@dataclass
class CommandResult:
    args: list
    code: int
    stdout: str = ""
    stderr: str = ""
    error: str = ""

    @property
    def ok(self):
        return self.code == 0 and not self.error


@dataclass
class Network:
    bssid: str
    ssid: str = ""
    freq: int = 0
    channel: int = 0
    signal: int = 0
    wps: bool = False
    wps_locked: object = None
    wps_version: str = ""
    security: str = ""
    model: str = ""
    device_name: str = ""
    manufacturer: str = ""
    band: str = ""

    def as_dict(self):
        return {
            "bssid": self.bssid,
            "ssid": self.ssid,
            "freq": self.freq,
            "channel": self.channel,
            "signal": self.signal,
            "wps": self.wps,
            "wps_locked": self.wps_locked,
            "wps_version": self.wps_version,
            "security": self.security,
            "model": self.model,
            "device_name": self.device_name,
            "manufacturer": self.manufacturer,
            "band": self.band,
        }


@dataclass
class ScanResult:
    networks: list = field(default_factory=list)
    source: str = ""
    error: str = ""
    demo: bool = False
    raw: str = ""

    def as_dict(self):
        return {
            "networks": [n.as_dict() for n in self.networks],
            "source": self.source,
            "error": self.error,
            "demo": self.demo,
            "raw": self.raw,
        }


def run(args, timeout=20, stdin_text=None, env=None):
    try:
        proc = subprocess.run(
            args,
            input=stdin_text,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            env=env,
        )
        return CommandResult(list(args), proc.returncode, proc.stdout, proc.stderr)
    except FileNotFoundError as exc:
        return CommandResult(list(args), 127, error=str(exc))
    except subprocess.TimeoutExpired as exc:
        return CommandResult(
            list(args),
            124,
            stdout=(exc.stdout or "") if isinstance(exc.stdout, str) else "",
            stderr=(exc.stderr or "") if isinstance(exc.stderr, str) else "",
            error="timeout",
        )
    except OSError as exc:
        return CommandResult(list(args), 1, error=str(exc))


def which(name):
    found = shutil.which(name)
    if found:
        return found
    # su often resets PATH; keep Termux binaries visible to root.
    prefix = os.environ.get("PREFIX")
    candidates = []
    if prefix:
        candidates.append(Path(prefix) / "bin" / name)
    candidates.append(Path("/data/data/com.termux/files/usr/bin") / name)
    for candidate in candidates:
        if candidate.is_file() and os.access(str(candidate), os.X_OK):
            return str(candidate)
    return None


def is_termux():
    prefix = os.environ.get("PREFIX", "")
    return "com.termux" in prefix or os.path.isdir("/data/data/com.termux/files/usr")


def is_root():
    try:
        return os.geteuid() == 0
    except AttributeError:
        return False


def su_binary():
    found = shutil.which("su")
    if found:
        return found
    for path in SU_PATHS:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def sudo_available():
    sudo = shutil.which("sudo")
    if not sudo:
        return False
    result = run([sudo, "-n", "true"], timeout=5)
    return result.code == 0


def root_command(args, non_interactive=True):
    """Wrap *args* so they run as root, or return None when impossible."""
    if is_root():
        return list(args)
    sudo = shutil.which("sudo")
    if sudo and (not non_interactive or sudo_available()):
        prefix = [sudo, "-n"] if non_interactive else [sudo]
        return prefix + list(args)
    su = su_binary()
    if su:
        return [su, "-c", shlex.join([str(a) for a in args])]
    if sudo:
        return [sudo, "-n"] + list(args)
    return None


def run_root(args, timeout=30, non_interactive=True):
    wrapped = root_command(args, non_interactive=non_interactive)
    if wrapped is None:
        return CommandResult(list(args), 1, error="no-root")
    return run(wrapped, timeout=timeout)


def _proc_net_dev_interfaces():
    """Read wireless-looking names from /proc/net/dev, tolerating Android restrictions."""
    try:
        path = Path("/proc/net/dev")
        if not path.exists():
            return set()
        text = path.read_text(errors="ignore")
    except OSError:
        return set()
    names = set()
    for line in text.splitlines():
        if ":" not in line:
            continue
        name = line.split(":", 1)[0].strip()
        if name.startswith(("wlan", "wlp", "swlan")):
            names.add(name)
    return names


def list_wireless_interfaces():
    """Return a sorted list of wireless interface names."""
    names = set()
    net_dir = Path("/sys/class/net")
    try:
        entries = list(net_dir.iterdir())
    except OSError:
        entries = []
    for entry in entries:
        try:
            if (entry / "wireless").exists() or (entry / "phy80211").exists():
                names.add(entry.name)
        except OSError:
            continue
    iw = which("iw")
    if iw:
        result = run([iw, "dev"], timeout=5)
        for match in re.finditer(r"Interface\s+(\S+)", result.stdout or ""):
            names.add(match.group(1))
    ip = which("ip")
    if ip:
        result = run([ip, "-o", "link", "show"], timeout=5)
        for match in re.finditer(r"^\d+:\s+([^:@]+)", result.stdout or "", re.M):
            name = match.group(1).strip()
            if name.startswith(("wlan", "swlan")):
                names.add(name)
    # Termux exposes wlan0 even when directory listing is restricted.
    for candidate in ("wlan0",):
        try:
            if (net_dir / candidate).exists():
                names.add(candidate)
        except OSError:
            pass
    if not names:
        names.update(_proc_net_dev_interfaces())
    return sorted(names)


def interface_details():
    """Return ``[{name, phy, type, monitor}]`` from ``iw dev`` and ``iw phy``."""
    iw = which("iw")
    if not iw:
        return []
    entries = []
    current = None
    current_phy = ""
    result = run([iw, "dev"], timeout=8)
    for line in (result.stdout or "").splitlines():
        phy_match = re.match(r"phy#(\d+)", line.strip())
        if phy_match:
            current_phy = "phy" + phy_match.group(1)
            current = None
            continue
        iface_match = re.match(r"\s*Interface\s+(\S+)", line)
        if iface_match:
            current = {"name": iface_match.group(1), "phy": current_phy, "type": "", "monitor": False}
            entries.append(current)
            continue
        if current is not None:
            type_match = re.match(r"\s*type\s+(\S+)", line)
            if type_match:
                current["type"] = type_match.group(1)
    phy_modes = {}
    phy = ""
    in_modes = False
    phy_result = run([iw, "phy"], timeout=8)
    for line in (phy_result.stdout or "").splitlines():
        wiphy_match = re.match(r"Wiphy\s+(phy\d+)", line)
        if wiphy_match:
            phy = wiphy_match.group(1)
            in_modes = False
            continue
        if "Supported interface modes" in line:
            in_modes = True
            continue
        if in_modes:
            stripped = line.strip()
            if stripped.startswith("*"):
                phy_modes.setdefault(phy, set()).add(stripped.lstrip("* ").strip().lower())
            elif stripped:
                in_modes = False
    for entry in entries:
        if not entry["phy"] and len(phy_modes) == 1:
            entry["phy"] = next(iter(phy_modes))
        entry["monitor"] = entry["type"] == "monitor" or "monitor" in phy_modes.get(entry["phy"], set())
    if not entries:
        entries = [
            {"name": name, "phy": "", "type": "unknown", "monitor": False}
            for name in list_wireless_interfaces()
        ]
    return entries


def monitor_support(iface):
    """Return True when *iface* is monitor mode or its phy supports monitor."""
    for entry in interface_details():
        if entry.get("name") == iface:
            return bool(entry.get("monitor"))
    return False


def preferred_interface(interfaces):
    """Pick the main WiFi interface; p2p0 is not suitable for WPS scans."""
    names = [name for name in interfaces if name]
    for name in names:
        if name == "wlan0":
            return name
    for name in names:
        if name.startswith("wlan"):
            return name
    for name in names:
        if name.startswith("swlan"):
            return name
    for name in names:
        if not name.startswith(("p2p", "ap", "rndis", "usb", "eth")):
            return name
    return ""


def choose_interface(configured, interfaces):
    """Use a configured interface unless it is a p2p interface with wlan available."""
    if configured and not configured.startswith("p2p"):
        return configured
    return preferred_interface(interfaces)


def interface_state(iface):
    state = {"name": iface, "up": False, "operstate": "unknown", "mac": ""}
    base = Path("/sys/class/net") / iface
    try:
        state["operstate"] = (base / "operstate").read_text().strip()
        state["up"] = state["operstate"] in ("up", "unknown")
    except OSError:
        pass
    try:
        state["mac"] = (base / "address").read_text().strip()
    except OSError:
        pass
    return state


def rfkill_blocked():
    rfkill = which("rfkill")
    if not rfkill:
        return None
    result = run([rfkill, "list", "wifi"], timeout=5)
    if not result.ok:
        return None
    return "Soft blocked: yes" in result.stdout or "Hard blocked: yes" in result.stdout


def wpa_supplicant_running():
    result = run(["pgrep", "-x", "wpa_supplicant"], timeout=5)
    return result.code == 0


def is_valid_bssid(value):
    return bool(re.fullmatch(r"(?i)([0-9a-f]{2}:){5}[0-9a-f]{2}", (value or "").strip()))


def normalize_bssid(value):
    value = (value or "").strip().lower()
    return value if is_valid_bssid(value) else ""


def freq_to_channel(freq):
    try:
        freq = int(freq)
    except (TypeError, ValueError):
        return 0
    if 2412 <= freq <= 2472:
        return (freq - 2407) // 5
    if freq == 2484:
        return 14
    if 5000 <= freq <= 5895:
        return (freq - 5000) // 5
    if 5955 <= freq <= 7115:
        return (freq - 5950) // 5
    return 0


def freq_to_band(freq):
    try:
        freq = int(freq)
    except (TypeError, ValueError):
        return ""
    if 2400 <= freq < 2500:
        return "2.4 GHz"
    if 5000 <= freq < 5925:
        return "5 GHz"
    if 5925 <= freq <= 7125:
        return "6 GHz"
    return ""


def _security_from_block(lines):
    joined = "\n".join(lines)
    if "WPA3" in joined or "SAE" in joined:
        return "WPA3"
    if "RSN" in joined:
        return "WPA2"
    if "WPA:" in joined:
        return "WPA"
    if "Privacy" in joined or "Encryption key:on" in joined:
        return "WEP/Other"
    return "Open"


def parse_iw_scan(text):
    networks = []
    current = None
    for raw in (text or "").splitlines():
        line = raw.rstrip()
        bss = re.match(r"^BSS\s+([0-9a-fA-F:]{17})", line)
        if bss:
            if current:
                networks.append(current)
            current = Network(bssid=bss.group(1).lower())
            continue
        if current is None:
            continue
        stripped = line.strip()
        field = stripped.lstrip("* ").strip()
        if stripped.startswith("freq:"):
            value = stripped.split(":", 1)[1].strip()
            current.freq = int(float(value)) if value else 0
            current.channel = freq_to_channel(current.freq)
            current.band = freq_to_band(current.freq)
        elif stripped.startswith("signal:"):
            match = re.search(r"(-?\d+(?:\.\d+)?)", stripped)
            if match:
                current.signal = int(float(match.group(1)))
        elif stripped.startswith("SSID:"):
            current.ssid = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("WPS:"):
            current.wps = True
            version = re.search(r"Version:\s*([0-9.]+)", stripped)
            if version:
                current.wps_version = version.group(1)
        elif "AP setup locked:" in stripped:
            value = stripped.split(":", 1)[1].strip()
            current.wps_locked = value.lower() not in ("0x00", "0", "no", "false")
        elif stripped.startswith("WPS State:"):
            current.wps_locked = "locked" in stripped.lower() and "unlocked" not in stripped.lower()
        elif field.startswith("Model:"):
            current.model = field.split(":", 1)[1].strip()
        elif field.startswith("Device name:"):
            current.device_name = field.split(":", 1)[1].strip()
        elif field.startswith("Manufacturer:"):
            current.manufacturer = field.split(":", 1)[1].strip()
        elif stripped.startswith(("RSN:", "WPA:", "WEP:")):
            current.security = _security_from_block([stripped])
        elif field.startswith("Authentication suites:"):
            if "SAE" in field:
                current.security = "WPA3"
    if current:
        networks.append(current)
    for net in networks:
        if not net.security:
            net.security = "Open"
        if not net.band and net.freq:
            net.band = freq_to_band(net.freq)
    return networks


def parse_iwlist_scan(text):
    networks = []
    current = None
    for raw in (text or "").splitlines():
        line = raw.rstrip()
        cell = re.match(r"^\s*Cell\s+\d+\s+-\s+Address:\s*([0-9a-fA-F:]{17})", line)
        if cell:
            if current:
                networks.append(current)
            current = Network(bssid=cell.group(1).lower())
            continue
        if current is None:
            continue
        stripped = line.strip()
        if stripped.startswith("Channel:"):
            try:
                current.channel = int(stripped.split(":", 1)[1].strip())
            except ValueError:
                current.channel = 0
        elif stripped.startswith("Frequency:"):
            match = re.search(r"([\d.]+)\s*GHz", stripped)
            if match:
                current.freq = int(float(match.group(1)) * 1000)
                current.band = freq_to_band(current.freq)
        elif stripped.startswith("Signal level="):
            match = re.search(r"(-?\d+)", stripped)
            if match:
                current.signal = int(match.group(1))
        elif stripped.startswith("ESSID:"):
            current.ssid = stripped.split(":", 1)[1].strip().strip('"')
        elif "WPS" in stripped:
            current.wps = True
            version = re.search(r"Version:\s*([0-9.]+)", stripped)
            if version:
                current.wps_version = version.group(1)
        elif stripped.startswith("Encryption key:"):
            current.security = "WEP/Other" if "on" in stripped.lower() else "Open"
    if current:
        networks.append(current)
    return networks


def parse_wpa_cli_scan_results(text):
    """Return ``{bssid: True}`` for rows whose flags contain ``[WPS]``."""
    found = {}
    for line in (text or "").splitlines():
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        bssid = parts[0].strip().lower()
        if not re.fullmatch(r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}", bssid):
            continue
        if "[WPS]" in parts[3]:
            found[bssid] = True
    return found


def _security_from_wpa_flags(flags):
    upper = (flags or "").upper()
    if "SAE" in upper or "WPA3" in upper:
        return "WPA3"
    if "WPA2" in upper:
        return "WPA2"
    if "WPA" in upper:
        return "WPA"
    if "WEP" in upper:
        return "WEP"
    return "Open"


def parse_wpa_cli_networks(text):
    """Parse ``wpa_cli scan_results`` into full :class:`Network` rows."""
    networks = []
    for line in (text or "").splitlines():
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        bssid = parts[0].strip().lower()
        if not re.fullmatch(r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}", bssid):
            continue
        try:
            freq = int(float(parts[1]))
        except (ValueError, IndexError):
            freq = 0
        try:
            signal = int(float(parts[2]))
        except (ValueError, IndexError):
            signal = 0
        flags = parts[3]
        ssid = parts[4].strip() if len(parts) > 4 else ""
        networks.append(
            Network(
                bssid=bssid,
                ssid=ssid,
                freq=freq,
                channel=freq_to_channel(freq) if freq else 0,
                signal=signal,
                wps="[WPS]" in flags,
                security=_security_from_wpa_flags(flags),
                band=freq_to_band(freq) if freq else "",
            )
        )
    return networks


def parse_cmd_wifi_scan_results(text):
    """Parse Android ``cmd wifi list-scan-results``.

    Columns are BSSID, frequency, RSSI, age, SSID and flags. The SSID may
    contain spaces; flags are the bracketed suffix.
    """
    networks = []
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line or line.lower().startswith("bssid"):
            continue
        match = re.match(
            r"^([0-9a-fA-F:]{17})\s+(\d+)\s+(-?\d+)\s+[0-9.]+\s+(.*)$", line
        )
        if not match:
            continue
        bssid, freq, rssi, rest = match.groups()
        flags = ""
        bracket = rest.find("[")
        if bracket >= 0:
            ssid = rest[:bracket].strip()
            flags = rest[bracket:].strip()
        else:
            ssid = rest.strip()
        try:
            freq = int(freq)
            rssi = int(rssi)
        except ValueError:
            continue
        networks.append(
            Network(
                bssid=bssid.lower(),
                ssid=ssid,
                freq=freq,
                channel=freq_to_channel(freq) if freq else 0,
                signal=rssi,
                wps="WPS" in flags.upper(),
                security=_security_from_wpa_flags(flags),
                band=freq_to_band(freq) if freq else "",
            )
        )
    return networks


def parse_termux_wifi_scaninfo(text):
    """Parse JSON from ``termux-wifi-scaninfo`` (Termux:API)."""
    try:
        data = json.loads(text or "[]")
    except (TypeError, ValueError):
        return []
    if isinstance(data, dict):
        data = data.get("results") or data.get("networks") or []
    if not isinstance(data, list):
        return []
    networks = []
    for item in data:
        if not isinstance(item, dict):
            continue
        bssid = str(item.get("bssid") or "").strip().lower()
        if not re.fullmatch(r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}", bssid):
            continue
        try:
            freq = int(item.get("frequency_mhz") or item.get("frequency") or 0)
        except (TypeError, ValueError):
            freq = 0
        try:
            rssi = int(item.get("rssi") or item.get("level") or 0)
        except (TypeError, ValueError):
            rssi = 0
        caps = str(item.get("capabilities") or item.get("flags") or "")
        ssid = str(item.get("ssid") or "")
        if ssid.startswith("<unknown"):
            ssid = ""
        networks.append(
            Network(
                bssid=bssid,
                ssid=ssid,
                freq=freq,
                channel=freq_to_channel(freq) if freq else 0,
                signal=rssi,
                wps="WPS" in caps.upper(),
                security=_security_from_wpa_flags(caps),
                band=freq_to_band(freq) if freq else "",
            )
        )
    return networks


def _android_cmd():
    found = which("cmd")
    if found:
        return found
    for path in ("/system/bin/cmd", "/system/xbin/cmd"):
        if Path(path).is_file():
            return path
    return ""


def _cmd_wifi_scan(iface, timeout=12):
    """Use Android's ``cmd wifi`` service; works without monitor mode."""
    cmd = _android_cmd()
    if not cmd:
        return "", "cmd wifi not found"
    errors = []
    runner = run_root if (is_root() or su_binary()) else run
    started = runner([cmd, "wifi", "start-scan"], timeout=5)
    if not started.ok:
        errors.append(started.stderr.strip() or started.error or "start-scan failed")
    time.sleep(2)
    deadline = time.time() + max(1, timeout)
    last = ""
    while time.time() < deadline:
        result = runner([cmd, "wifi", "list-scan-results"], timeout=10)
        if result.ok and result.stdout.strip():
            last = result.stdout
            if any(line.strip() and not line.strip().lower().startswith("bssid") for line in last.splitlines()):
                return last, ""
        errors.append(result.stderr.strip() or result.error or "list-scan-results failed")
        time.sleep(1)
    return last, "; ".join(e for e in errors if e)


def _termux_wifi_scan(timeout=10):
    """Use Termux:API's ``termux-wifi-scaninfo`` when installed."""
    tool = which("termux-wifi-scaninfo")
    if not tool:
        return "", "termux-wifi-scaninfo not installed"
    result = run([tool], timeout=timeout)
    if result.ok and result.stdout.strip():
        return result.stdout, ""
    return "", result.stderr.strip() or result.error or "termux-wifi-scaninfo failed"


def _wpa_cli_scan(iface, timeout=10):
    """Ask the running supplicant to scan and return its ``scan_results``."""
    wpa = which("wpa_cli")
    if not wpa:
        return "", ""
    bases = [[wpa, "-p", ctrl, "-i", iface] for ctrl in WPA_CTRL_DIRS]
    bases.append([wpa, "-i", iface])
    for base in bases:
        status = run_root(base + ["status"], timeout=5)
        if status.code != 0 or "wpa_state" not in (status.stdout or ""):
            continue
        run_root(base + ["scan"], timeout=10)
        deadline = time.time() + max(1, timeout)
        last = ""
        while time.time() < deadline:
            result = run_root(base + ["scan_results"], timeout=10)
            if result.ok and "bssid / frequency" in (result.stdout or ""):
                last = result.stdout
                rows = [line for line in result.stdout.splitlines() if line.strip()]
                if len(rows) > 1:
                    return last, " ".join(base[:4])
            time.sleep(1)
        if last:
            return last, " ".join(base[:4])
    return "", ""


def merge_scan_networks(groups):
    """Merge scan sources by BSSID; one source may expose WPS while another does not."""
    merged = {}
    for group in groups:
        for net in group:
            key = net.bssid
            if key not in merged:
                merged[key] = net
                continue
            old = merged[key]
            for attr in (
                "ssid",
                "freq",
                "channel",
                "signal",
                "model",
                "device_name",
                "manufacturer",
                "band",
                "wps_version",
            ):
                if not getattr(old, attr) and getattr(net, attr):
                    setattr(old, attr, getattr(net, attr))
            if (not old.security or old.security == "Open") and net.security and net.security != "Open":
                old.security = net.security
            old.wps = old.wps or net.wps
            if net.wps_locked is not None:
                old.wps_locked = net.wps_locked
    return list(merged.values())


def scan_networks(iface, timeout=25):
    """Run ``iw``/``iwlist`` and the supplicant scan, then merge the results."""
    if not iface:
        return ScanResult(error="no-interface")
    iw = which("iw")
    iwlist = which("iwlist")
    groups = []
    raws = []
    sources = []
    errors = []
    ip = which("ip")
    if ip:
        run_root([ip, "link", "set", iface, "up"], timeout=5)
    if iw:
        result = run_root([iw, "dev", iface, "scan"], timeout=timeout)
        if not result.ok and "doesn't support scanning" in (result.stderr or "").lower():
            run_root(["/system/bin/svc", "wifi", "enable"], timeout=5)
            time.sleep(2)
            result = run_root([iw, "dev", iface, "scan"], timeout=timeout)
        if result.ok and "BSS " in (result.stdout or ""):
            groups.append(parse_iw_scan(result.stdout))
            raws.append("### iw\n" + result.stdout)
            sources.append("iw")
        else:
            errors.append(result.stderr.strip() or result.error or "iw failed")
    if iwlist:
        result = run_root([iwlist, iface, "scan"], timeout=timeout)
        if result.ok and "Cell " in (result.stdout or ""):
            groups.append(parse_iwlist_scan(result.stdout))
            raws.append("### iwlist\n" + result.stdout)
            sources.append("iwlist")
        else:
            errors.append(result.stderr.strip() or result.error or "iwlist failed")
    if not iw and not iwlist:
        errors.append("iw/iwlist not installed")
    networks = merge_scan_networks(groups)
    if not networks or not any(net.wps for net in networks):
        wpa_out, wpa_error = _wpa_cli_scan(iface, timeout=min(10, timeout))
        if wpa_out:
            wpa_networks = parse_wpa_cli_networks(wpa_out)
            if wpa_networks:
                groups.append(wpa_networks)
                raws.append("### wpa_cli\n" + wpa_out)
                sources.append("wpa_cli")
                networks = merge_scan_networks(groups)
        elif wpa_error:
            errors.append("wpa_cli: " + wpa_error)
    if not networks or not any(net.wps for net in networks):
        cmd_out, cmd_error = _cmd_wifi_scan(iface, timeout=min(12, timeout))
        if cmd_out:
            cmd_networks = parse_cmd_wifi_scan_results(cmd_out)
            if cmd_networks:
                groups.append(cmd_networks)
                raws.append("### cmd wifi\n" + cmd_out)
                sources.append("cmd_wifi")
                networks = merge_scan_networks(groups)
        elif cmd_error:
            errors.append("cmd wifi: " + cmd_error)
    if not networks or not any(net.wps for net in networks):
        termux_out, termux_error = _termux_wifi_scan(timeout=min(10, timeout))
        if termux_out:
            termux_networks = parse_termux_wifi_scaninfo(termux_out)
            if termux_networks:
                groups.append(termux_networks)
                raws.append("### termux-wifi-scaninfo\n" + termux_out)
                sources.append("termux_api")
                networks = merge_scan_networks(groups)
        elif termux_error:
            errors.append("termux_api: " + termux_error)
    if networks:
        return ScanResult(networks, source="+".join(sources), raw="\n".join(raws))
    return ScanResult(error="; ".join(e for e in errors if e))

def demo_networks():
    raw = [
        ("AA:BB:CC:11:22:01", "Koti_5G", 5180, -41, True, False, "WPA2", "FRITZ!Box 7590", "AVM"),
        ("AA:BB:CC:11:22:02", "DNA-WiFi-2.4G", 2437, -57, True, True, "WPA2", "Inteno XG6846", "Inteno"),
        ("AA:BB:CC:11:22:03", "Elisa-8F2A", 2462, -63, True, False, "WPA2", "Technicolor CGA4233", "Technicolor"),
        ("AA:BB:CC:11:22:04", "Talo_2", 2412, -70, False, None, "WPA2", "", ""),
        ("AA:BB:CC:11:22:05", "Guest", 2417, -78, False, None, "Open", "", ""),
        ("AA:BB:CC:11:22:06", "Mokkula-4G", 2442, -84, True, False, "WPA2", "Huawei B715", "Huawei"),
    ]
    networks = []
    for bssid, ssid, freq, signal, wps, locked, security, model, vendor in raw:
        networks.append(
            Network(
                bssid=bssid,
                ssid=ssid,
                freq=freq,
                channel=freq_to_channel(freq),
                signal=signal,
                wps=wps,
                wps_locked=locked,
                wps_version="1.0" if wps else "",
                security=security,
                model=model,
                manufacturer=vendor,
                band=freq_to_band(freq),
            )
        )
    return networks


def demo_scan():
    return ScanResult(demo_networks(), source="demo", demo=True)


def tail_text(path, lines=80):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            content = handle.readlines()
        return "".join(content[-lines:])
    except OSError:
        return ""


def human_size(size):
    try:
        size = float(size)
    except (TypeError, ValueError):
        return "?"
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return "{:.0f} {}".format(size, unit) if unit == "B" else "{:.1f} {}".format(size, unit)
        size /= 1024
    return "?"


def human_time(timestamp):
    try:
        return time.strftime("%Y-%m-%d %H:%M", time.localtime(float(timestamp)))
    except (TypeError, ValueError, OSError):
        return "?"
