import unittest
from unittest import mock

from wifiatk import pixie, system
from wifiatk.system import CommandResult, Network

WPS_LOG = """
WPS: Enrollee Nonce - hexdump(len=16): 00 11 22 33 44 55 66 77 88 99 aa bb cc dd ee ff
WPS: DH own Public Key - hexdump(len=192): aa bb
WPS: DH peer Public Key - hexdump(len=192): cc dd
WPS: AuthKey - hexdump(len=32): 01 02
WPS: E-Hash1 - hexdump(len=32): 03 04
WPS: E-Hash2 - hexdump(len=32): 05 06
WPS: Network Key - hexdump(len=8): 73 65 63 72 65 74 31 32
"""


class PixieTests(unittest.TestCase):
    def test_parse_wps_debug_and_network_key(self):
        fields = pixie.parse_wps_debug(WPS_LOG)
        self.assertEqual(fields["Enrollee Nonce"], "00112233445566778899AABBCCDDEEFF")
        self.assertEqual(fields["AuthKey"], "0102")
        self.assertEqual(pixie._decode_network_key(fields["Network Key"]), "secret12")

    def test_parse_pixiewps_pin(self):
        self.assertEqual(pixie.parse_pixiewps_pin("[+] WPS pin: '12345670'"), "12345670")
        self.assertEqual(pixie.parse_pixiewps_pin("[+] WPS pin: 87654321"), "87654321")
        self.assertEqual(pixie.parse_pixiewps_pin("no pin here"), "")

    def test_run_pixie_without_pixiewps_is_honest(self):
        with mock.patch.object(pixie, "pixiewps_path", return_value=None):
            result = pixie.run_pixie("wlan0", Network(bssid="aa:bb:cc:dd:ee:ff"))
        self.assertFalse(result.ok)
        self.assertIn("pixiewps", result.error)

    def test_run_pixie_recovers_pin_and_psk(self):
        fields = pixie.parse_wps_debug(WPS_LOG)
        final = dict(fields)
        final["Network Key"] = "7365637265743132"
        with mock.patch.object(pixie, "pixiewps_path", return_value="/bin/pixiewps"), mock.patch.object(
            pixie, "which", return_value="/bin/wpa_cli"
        ), mock.patch.object(
            pixie,
            "_start_debug_supplicant",
            return_value={"ok": True, "ctrl_dir": "/tmp/pixie", "log": "/tmp/pixie.log"},
        ), mock.patch.object(
            pixie, "_wpa_cli", return_value=CommandResult([], 0, stdout="OK")
        ), mock.patch.object(
            pixie, "_wait_for_fields", side_effect=[(fields, ""), (final, "")]
        ), mock.patch.object(
            pixie, "_run_pixiewps", return_value=("12345670", "[+] WPS pin: '12345670'")
        ), mock.patch.object(
            pixie, "_stop_debug_supplicant"
        ):
            result = pixie.run_pixie(
                "wlan0", Network(bssid="aa:bb:cc:dd:ee:ff", ssid="Test"), {"pixie_force": True}
            )
        self.assertTrue(result.ok)
        self.assertEqual(result.pin, "12345670")
        self.assertEqual(result.psk, "secret12")
        self.assertEqual(result.backend, "wpa_supplicant+pixiewps")

    def test_interface_details_reports_monitor_support(self):
        dev = "phy#0\n\tInterface wlan0\n\t\ttype managed\n"
        phy = (
            "Wiphy phy0\n"
            "\tSupported interface modes:\n"
            "\t\t * IBSS\n"
            "\t\t * managed\n"
            "\t\t * monitor\n"
        )
        with mock.patch.object(system, "which", return_value="/usr/bin/iw"), mock.patch.object(
            system,
            "run",
            side_effect=[CommandResult([], 0, stdout=dev), CommandResult([], 0, stdout=phy)],
        ):
            details = system.interface_details()
        self.assertEqual(details, [{"name": "wlan0", "phy": "phy0", "type": "managed", "monitor": True}])

    def test_interface_details_without_monitor(self):
        dev = "phy#0\n\tInterface wlan0\n\t\ttype managed\n"
        phy = "Wiphy phy0\n\tSupported interface modes:\n\t\t * managed\n"
        with mock.patch.object(system, "which", return_value="/usr/bin/iw"), mock.patch.object(
            system,
            "run",
            side_effect=[CommandResult([], 0, stdout=dev), CommandResult([], 0, stdout=phy)],
        ):
            details = system.interface_details()
        self.assertFalse(details[0]["monitor"])


if __name__ == "__main__":
    unittest.main()
