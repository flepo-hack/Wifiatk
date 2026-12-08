import json
import os
import tempfile
import unittest
from unittest import mock

from wifiatk import wps
from wifiatk.system import CommandResult, Network


class WpsPinTests(unittest.TestCase):
    def test_checksum_known_pin(self):
        self.assertEqual(wps.wps_checksum("1234567"), 0)
        self.assertEqual(wps.make_pin("1234567"), "12345670")
        self.assertEqual(wps.normalize_pin("12345670"), "12345670")
        self.assertEqual(wps.normalize_pin("1234567"), "12345670")
        self.assertEqual(wps.normalize_pin("12345678"), "")

    def test_candidates_are_valid_and_include_defaults(self):
        pins = wps.pin_candidates("aa:bb:cc:dd:ee:ff", "TestNet")
        self.assertIn("12345670", pins)
        self.assertIn("00000000", pins)
        self.assertTrue(all(len(pin) == 8 for pin in pins))
        self.assertTrue(all(wps.wps_checksum(pin[:7]) == int(pin[7]) for pin in pins))

    def test_explicit_pin_wins(self):
        self.assertEqual(wps.pin_candidates(explicit="12345670"), ["12345670"])
        self.assertEqual(wps.pin_candidates(explicit="bad"), [])


class WpsBackendTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(os.environ, {"WIFIATK_HOME": self.tmp.name}, clear=False)
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_find_ctrl_dir(self):
        with mock.patch.object(wps, "status", return_value="wpa_state=COMPLETED\n"):
            with mock.patch("pathlib.Path.exists", return_value=True):
                self.assertTrue(wps.find_ctrl_dir("wlan0"))

    def test_try_pin_success(self):
        def fake_run(command, timeout=15):
            if "wps_pin" in command:
                return CommandResult(command, 0, "OK\n")
            if "status" in command:
                return CommandResult(command, 0, "wpa_state=COMPLETED\nssid=Test\n")
            if "list_networks" in command:
                return CommandResult(command, 0, "network id / ssid / bssid / flags\n0\tTest\taa:bb\t[CURRENT]\n")
            if "get_network" in command:
                return CommandResult(command, 0, "ssid=Test\npsk=secret-pass\n")
            return CommandResult(command, 0, "OK\n")

        backend = wps.Backend("wlan0", ctrl_dir="/tmp/wps-ctrl")
        with mock.patch.object(wps, "wpa_cli_path", return_value="/bin/wpa_cli"), \
             mock.patch.object(wps, "is_root", return_value=True), \
             mock.patch.object(wps, "run", side_effect=fake_run):
            result = wps.try_pin("wlan0", "aa:bb:cc:dd:ee:ff", "12345670", timeout=1, backend=backend)

        self.assertTrue(result.ok)
        self.assertEqual(result.pin, "12345670")
        self.assertEqual(result.psk, "secret-pass")

    def test_try_pin_failure(self):
        def fake_run(command, timeout=15):
            if "wps_pin" in command:
                return CommandResult(command, 1, "FAIL\n")
            return CommandResult(command, 0, "OK\n")

        backend = wps.Backend("wlan0", ctrl_dir="/tmp/wps-ctrl")
        with mock.patch.object(wps, "wpa_cli_path", return_value="/bin/wpa_cli"), \
             mock.patch.object(wps, "is_root", return_value=True), \
             mock.patch.object(wps, "run", side_effect=fake_run):
            result = wps.try_pin("wlan0", "aa:bb:cc:dd:ee:ff", "12345670", timeout=1, backend=backend)

        self.assertFalse(result.ok)
        self.assertIn("wps_pin failed", result.error)

    def test_try_pbc_success(self):
        def fake_run(command, timeout=15):
            if "wps_pbc" in command:
                return CommandResult(command, 0, "OK\n")
            if "status" in command:
                return CommandResult(command, 0, "wpa_state=COMPLETED\nssid=Test\n")
            if "list_networks" in command:
                return CommandResult(command, 0, "0\tTest\taa:bb\t[CURRENT]\n")
            if "get_network" in command:
                return CommandResult(command, 0, "ssid=Test\npsk=secret-pass\n")
            return CommandResult(command, 0, "OK\n")

        backend = wps.Backend("wlan0", ctrl_dir="/tmp/wps-ctrl")
        with mock.patch.object(wps, "wpa_cli_path", return_value="/bin/wpa_cli"), \
             mock.patch.object(wps, "is_root", return_value=True), \
             mock.patch.object(wps, "run", side_effect=fake_run):
            result = wps.try_pbc("wlan0", "aa:bb:cc:dd:ee:ff", timeout=1, backend=backend)

        self.assertTrue(result.ok)
        self.assertEqual(result.psk, "secret-pass")

    def test_dry_run_and_pixie_are_honest(self):
        network = Network(bssid="aa:bb:cc:dd:ee:ff", ssid="Test")
        dry = wps.run_attack("wlan0", network, "brute", dry_run=True)
        self.assertIn("wps_pin", dry.command)
        pixie = wps.run_attack("wlan0", network, "pixie")
        self.assertFalse(pixie.ok)
        self.assertIn("pixiewps", pixie.error)

    def test_null_pin_is_tried_first(self):
        network = Network(bssid="aa:bb:cc:dd:ee:ff", ssid="Test")
        backend = wps.Backend("wlan0", ctrl_dir="/tmp/wps-ctrl")
        with mock.patch.object(wps, "pin_candidates", return_value=["12345670"]), mock.patch.object(
            wps, "ensure_backend", return_value=backend
        ), mock.patch.object(
            wps, "try_pin", return_value=wps.WpsResult(ok=True, pin="")
        ) as try_pin, mock.patch.object(wps.time, "sleep"):
            result = wps.run_attack("wlan0", network, "brute", {"null_pin": True})
        self.assertTrue(result.ok)
        self.assertEqual(try_pin.call_args[0][2], "")

    def test_wps_cli_support_lists_commands(self):
        with mock.patch.object(wps, "wpa_cli_path", return_value="/bin/wpa_cli"), \
             mock.patch.object(wps, "run", return_value=CommandResult([], 0, "wps_pin\nwps_pbc\n")):
            self.assertEqual(wps.wps_cli_support(), ["wps_pin", "wps_pbc"])

    def test_backend_state_reports_fail_and_warn(self):
        with mock.patch.object(wps, "wpa_cli_path", return_value=None):
            state, detail = wps.backend_state("wlan0")
        self.assertEqual(state, "fail")
        self.assertIn("wpa_cli", detail)

        with mock.patch.object(wps, "wpa_cli_path", return_value="/bin/wpa_cli"), \
             mock.patch.object(wps, "find_ctrl_dir", return_value=""), \
             mock.patch.object(wps, "wpa_supplicant_path", return_value="/bin/wpa_supplicant"):
            state, detail = wps.backend_state("wlan0")
        self.assertEqual(state, "warn")
        self.assertIn("no control socket", detail)

    def test_auto_scans_and_attacks_wps_networks(self):
        target = Network(ssid="Target", bssid="aa:bb:cc:dd:ee:01", wps=True)
        scanned = mock.Mock(networks=[target])
        backend = mock.Mock(ok=True, ctrl_dir="/tmp")
        lines = []
        with mock.patch("wifiatk.system.scan_networks", return_value=scanned), \
             mock.patch.object(wps, "ensure_backend", return_value=backend), \
             mock.patch.object(wps, "try_pin", return_value=wps.WpsResult(ok=True, pin="12345670", psk="secret")), \
             mock.patch.object(wps, "save_result", return_value="/tmp/report"):
            result = wps.run_attack("wlan0", Network(bssid="", ssid="all"), "auto", {}, on_line=lines.append)
        self.assertTrue(result.ok)
        self.assertEqual(result.pin, "12345670")
        self.assertTrue(any("target: Target" in line for line in lines))

    def test_save_result_writes_report_and_cracked_entry(self):
        network = Network(bssid="aa:bb:cc:dd:ee:ff", ssid="Test")
        result = wps.WpsResult(ok=True, pin="12345670", psk="secret-pass")
        path = wps.save_result(result, network, "brute", {"html_report": True})
        self.assertTrue(os.path.exists(path))
        cracked = os.path.join(self.tmp.name, ".local", "share", "wifiatk", "reports", "cracked.json")
        self.assertTrue(os.path.exists(cracked))
        with open(cracked, encoding="utf-8") as handle:
            entries = json.load(handle)
        self.assertEqual(entries[0]["pin"], "12345670")
        self.assertEqual(entries[0]["psk"], "secret-pass")


if __name__ == "__main__":
    unittest.main()
