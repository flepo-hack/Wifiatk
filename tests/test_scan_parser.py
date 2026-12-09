import unittest
from unittest import mock

from wifiatk import system
from wifiatk.system import (
    CommandResult,
    Network,
    choose_interface,
    demo_networks,
    freq_to_band,
    freq_to_channel,
    is_valid_bssid,
    normalize_bssid,
    parse_cmd_wifi_scan_results,
    parse_iw_scan,
    parse_iwlist_scan,
    parse_termux_wifi_scaninfo,
    parse_wpa_cli_networks,
    parse_wpa_cli_scan_results,
    preferred_interface,
)

IW_SCAN = """
BSS 00:11:22:33:44:55(on wlan0)
        freq: 2412
        signal: -42.00 dBm
        SSID: TestNet
        RSN:     * Version: 1
                 * Group cipher: CCMP
        WPS:     * Version: 1.0
                 * AP setup locked: 0x00
                 * Model: Test Router
                 * Device name: test-ap
                 * Manufacturer: TestCo

BSS aa:bb:cc:dd:ee:ff(on wlan0)
        freq: 5180
        signal: -71.50 dBm
        SSID: LockedNet
        RSN:     * Version: 1
                 * Authentication suites: SAE
        WPS:     * Version: 2.0
                 * AP setup locked: 0x01
"""

CMD_WIFI_SCAN = """
    BSSID              Frequency      RSSI           Age(sec)     SSID                                 Flags
  98:97:cc:50:f6:bf       5240        -90              4.404    NW-DQA-FYH_5G1                    [WPA2-PSK-CCMP][RSN-PSK-CCMP][WPA-PSK-CCMP][ESS]
  a8:15:4d:3f:01:22       2472        -72              4.403    z n r j 3 z                       [WPA-PSK-TKIP+CCMP][WPA2-PSK-TKIP+CCMP][RSN-PSK-TKIP+CCMP][ESS][WPS]
"""

TERMUX_SCAN = """
[
  {"bssid": "68:8b:0f:f6:6f:96", "frequency_mhz": 2412, "rssi": -50, "ssid": "CMCC-nJtm",
   "capabilities": "[WPA2-PSK-CCMP][WPS]"},
  {"bssid": "aa:bb:cc:dd:ee:ff", "frequency_mhz": 5180, "rssi": -61, "ssid": "Office 5G",
   "capabilities": "[RSN-PSK-CCMP]"}
]
"""

IWLIST_SCAN = """
wlan0     Scan completed :
          Cell 01 - Address: 00:11:22:33:44:55
                    Channel:6
                    Frequency:2.437 GHz (Channel 6)
                    Signal level=-55 dBm
                    Encryption key:on
                    ESSID:"OldNet"
                    WPS: Version: 1.0
"""


class ScanParserTests(unittest.TestCase):
    def test_parse_iw_scan(self):
        networks = parse_iw_scan(IW_SCAN)
        self.assertEqual(len(networks), 2)
        first = networks[0]
        self.assertEqual(first.bssid, "00:11:22:33:44:55")
        self.assertEqual(first.ssid, "TestNet")
        self.assertEqual(first.channel, 1)
        self.assertEqual(first.signal, -42)
        self.assertTrue(first.wps)
        self.assertFalse(first.wps_locked)
        self.assertEqual(first.model, "Test Router")
        self.assertEqual(first.device_name, "test-ap")
        self.assertEqual(first.manufacturer, "TestCo")
        self.assertEqual(first.security, "WPA2")
        second = networks[1]
        self.assertEqual(second.channel, 36)
        self.assertEqual(second.signal, -71)
        self.assertTrue(second.wps_locked)
        self.assertEqual(second.security, "WPA3")

    def test_parse_cmd_wifi_scan_results(self):
        networks = parse_cmd_wifi_scan_results(CMD_WIFI_SCAN)
        self.assertEqual(len(networks), 2)
        first, second = networks
        self.assertEqual(first.bssid, "98:97:cc:50:f6:bf")
        self.assertEqual(first.channel, 48)
        self.assertEqual(first.signal, -90)
        self.assertEqual(first.security, "WPA2")
        self.assertFalse(first.wps)
        self.assertEqual(second.ssid, "z n r j 3 z")
        self.assertTrue(second.wps)
        self.assertEqual(second.channel, 13)

    def test_parse_termux_wifi_scaninfo(self):
        networks = parse_termux_wifi_scaninfo(TERMUX_SCAN)
        self.assertEqual(len(networks), 2)
        self.assertEqual(networks[0].ssid, "CMCC-nJtm")
        self.assertTrue(networks[0].wps)
        self.assertEqual(networks[0].channel, 1)
        self.assertEqual(networks[1].ssid, "Office 5G")
        self.assertFalse(networks[1].wps)
        self.assertEqual(networks[1].channel, 36)

    def test_scan_networks_falls_back_to_cmd_wifi(self):
        def fake_run(args, timeout=30):
            if "start-scan" in args:
                return CommandResult(args, 0)
            if "list-scan-results" in args:
                return CommandResult(args, 0, stdout=CMD_WIFI_SCAN)
            return CommandResult(args, 0)

        with mock.patch.object(system, "which", side_effect=lambda name: "/system/bin/cmd" if name == "cmd" else None), \
             mock.patch.object(system, "is_root", return_value=False), \
             mock.patch.object(system, "su_binary", return_value=None), \
             mock.patch.object(system, "run", side_effect=fake_run), \
             mock.patch.object(system.time, "sleep"):
            result = system.scan_networks("wlan0", timeout=3)
        self.assertEqual(result.source, "cmd_wifi")
        self.assertEqual(len(result.networks), 2)
        self.assertTrue(any(net.wps for net in result.networks))

    def test_parse_iwlist_scan(self):
        networks = parse_iwlist_scan(IWLIST_SCAN)
        self.assertEqual(len(networks), 1)
        net = networks[0]
        self.assertEqual(net.bssid, "00:11:22:33:44:55")
        self.assertEqual(net.ssid, "OldNet")
        self.assertEqual(net.channel, 6)
        self.assertEqual(net.signal, -55)
        self.assertTrue(net.wps)

    def test_frequency_helpers(self):
        self.assertEqual(freq_to_channel(2412), 1)
        self.assertEqual(freq_to_channel(2437), 6)
        self.assertEqual(freq_to_channel(5180), 36)
        self.assertEqual(freq_to_band(2437), "2.4 GHz")
        self.assertEqual(freq_to_band(5180), "5 GHz")

    def test_bssid_validation(self):
        self.assertTrue(is_valid_bssid("AA:BB:CC:DD:EE:FF"))
        self.assertFalse(is_valid_bssid("AA:BB:CC:DD:EE"))
        self.assertEqual(normalize_bssid("AA:BB:CC:DD:EE:FF"), "aa:bb:cc:dd:ee:ff")
        self.assertEqual(normalize_bssid("nope"), "")

    def test_proc_net_dev_tolerates_permission_error(self):
        with mock.patch("pathlib.Path.exists", side_effect=PermissionError):
            self.assertEqual(system._proc_net_dev_interfaces(), set())

    def test_proc_net_dev_parses_wireless_names(self):
        sample = "Inter-|   Receive\n face |bytes\n  wlan0: 1 2 3\n  swlan0: 4 5 6\n  eth0: 7 8 9\n"
        with mock.patch("pathlib.Path.exists", return_value=True), mock.patch(
            "pathlib.Path.read_text", return_value=sample
        ):
            self.assertEqual(system._proc_net_dev_interfaces(), {"wlan0", "swlan0"})

    def test_interface_list_survives_restricted_proc(self):
        with mock.patch("wifiatk.system.which", return_value=None), mock.patch(
            "pathlib.Path.iterdir", side_effect=PermissionError
        ), mock.patch("pathlib.Path.exists", side_effect=PermissionError):
            self.assertEqual(system.list_wireless_interfaces(), [])

    def test_parse_wpa_cli_wps_flags(self):
        sample = (
            "bssid / frequency / signal level / flags / ssid\n"
            "aa:bb:cc:dd:ee:01\t2412\t-40\t[WPS][ESS]\tTest\n"
            "aa:bb:cc:dd:ee:02\t2437\t-60\t[ESS]\tOther\n"
        )
        self.assertEqual(parse_wpa_cli_scan_results(sample), {"aa:bb:cc:dd:ee:01": True})

    def test_scan_falls_back_to_wpa_cli_when_iw_cannot_scan(self):
        wpa_out = (
            "bssid / frequency / signal level / flags / ssid\n"
            "aa:bb:cc:dd:ee:01\t2412\t-40\t[WPA2-PSK-CCMP][WPS][ESS]\tTarget\n"
        )

        def fake_run_root(args, timeout=30):
            if "wpa_cli" in args[0] and args[-1] == "status":
                return CommandResult(args, 0, stdout="wpa_state=COMPLETED\n")
            if "wpa_cli" in args[0] and args[-1] == "scan":
                return CommandResult(args, 0, stdout="OK\n")
            if "wpa_cli" in args[0] and args[-1] == "scan_results":
                return CommandResult(args, 0, stdout=wpa_out)
            if "iwlist" in args[0]:
                return CommandResult(args, 1, stderr="iwlist failed")
            return CommandResult(args, 1, stderr="iw failed")

        with mock.patch(
            "wifiatk.system.which",
            side_effect=lambda name: "/usr/bin/" + name if name in ("iw", "iwlist", "wpa_cli") else None,
        ), mock.patch("wifiatk.system.run_root", side_effect=fake_run_root):
            result = system.scan_networks("wlan0")

        self.assertEqual(result.source, "wpa_cli")
        self.assertEqual(len(result.networks), 1)
        self.assertTrue(result.networks[0].wps)
        self.assertEqual(result.networks[0].security, "WPA2")
        self.assertEqual(result.networks[0].ssid, "Target")
        self.assertEqual(parse_wpa_cli_networks(wpa_out)[0].channel, 1)

    def test_scan_merges_wps_from_iwlist(self):
        iw_out = "BSS aa:bb:cc:dd:ee:01(on wlan0)\n\tfreq: 2412\n\tSSID: Test\n\tsignal: -50\n"
        iwlist_out = (
            "wlan0     Scan completed :\n"
            "          Cell 01 - Address: AA:BB:CC:DD:EE:01\n"
            "                    Channel:1\n"
            '                    ESSID:"Test"\n'
            "                    WPS: Version: 1.0\n"
        )
        with mock.patch(
            "wifiatk.system.which",
            side_effect=lambda name: "/usr/bin/" + name if name in ("iw", "iwlist") else None,
        ), mock.patch(
            "wifiatk.system.run_root",
            side_effect=[CommandResult([], 0, stdout=iw_out), CommandResult([], 0, stdout=iwlist_out)],
        ):
            result = system.scan_networks("wlan0")
        self.assertEqual(result.source, "iw+iwlist")
        self.assertEqual(len(result.networks), 1)
        self.assertTrue(result.networks[0].wps)
        self.assertEqual(result.networks[0].ssid, "Test")

    def test_preferred_interface_skips_p2p(self):
        self.assertEqual(preferred_interface(["p2p0", "wlan0"]), "wlan0")
        self.assertEqual(preferred_interface(["p2p0", "wlan1"]), "wlan1")
        self.assertEqual(preferred_interface(["p2p0", "swlan0"]), "swlan0")
        self.assertEqual(preferred_interface(["p2p0"]), "")
        self.assertEqual(preferred_interface([]), "")

    def test_choose_interface_replaces_saved_p2p(self):
        self.assertEqual(choose_interface("p2p0", ["p2p0", "wlan0"]), "wlan0")
        self.assertEqual(choose_interface("wlan1", ["p2p0", "wlan0"]), "wlan1")
        self.assertEqual(choose_interface("", ["p2p0", "wlan0"]), "wlan0")
        self.assertEqual(choose_interface("p2p0", ["p2p0"]), "")

    def test_scan_result_keeps_raw_for_debug(self):
        result = system.ScanResult(raw="BSS 00:11:22:33:44:55")
        self.assertEqual(result.as_dict()["raw"], "BSS 00:11:22:33:44:55")

    def test_demo_networks(self):
        networks = demo_networks()
        self.assertGreaterEqual(len(networks), 4)
        self.assertTrue(any(net.wps for net in networks))
        self.assertTrue(any(net.wps_locked for net in networks))
        self.assertTrue(all(isinstance(net, Network) for net in networks))


if __name__ == "__main__":
    unittest.main()
