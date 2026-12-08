import unittest
from unittest import mock

from wifiatk import methods


class MethodMatrixTests(unittest.TestCase):
    def test_internal_wps_is_ready_but_monitor_methods_are_not(self):
        with mock.patch.object(methods, "which", return_value="/usr/bin/tool"), mock.patch.object(
            methods, "interface_details", return_value=[{"name": "wlan0", "monitor": False}]
        ):
            rows = {row["id"]: row for row in methods.method_rows()}
        self.assertTrue(rows["wps-pixie"]["internal"])
        self.assertTrue(rows["wps-pin"]["internal"])
        self.assertFalse(rows["pmkid"]["internal"])
        self.assertFalse(rows["pmkid"]["usb_monitor"])
        self.assertIn("USB monitor", rows["pmkid"]["status"])

    def test_missing_tools_are_reported(self):
        def fake_which(name):
            return None if name == "pixiewps" else "/usr/bin/" + name

        with mock.patch.object(methods, "which", side_effect=fake_which), mock.patch.object(
            methods, "interface_details", return_value=[]
        ):
            rows = {row["id"]: row for row in methods.method_rows()}
        self.assertFalse(rows["wps-pixie"]["internal"])
        self.assertIn("pixiewps", rows["wps-pixie"]["missing"])


if __name__ == "__main__":
    unittest.main()
