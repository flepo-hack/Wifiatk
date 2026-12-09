import contextlib
import io
import json
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from wifiatk import cli
from wifiatk.cli import main


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(
            os.environ,
            {
                "WIFIATK_HOME": self.tmp.name,
                "WIFIATK_NONINTERACTIVE": "1",
                "NO_COLOR": "1",
            },
            clear=False,
        )
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def run_cli(self, args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = main(args)
        return code, out.getvalue()

    def test_resolve_iface_prefers_wlan_over_p2p(self):
        ctx = SimpleNamespace(cfg={}, demo=False)
        with mock.patch.object(cli, "list_wireless_interfaces", return_value=["p2p0", "wlan0"]):
            self.assertEqual(cli.resolve_iface(ctx), "wlan0")

    def test_resolve_iface_ignores_saved_p2p(self):
        ctx = SimpleNamespace(cfg={"iface": "p2p0"}, demo=False)
        with mock.patch.object(cli, "list_wireless_interfaces", return_value=["p2p0", "wlan0"]):
            self.assertEqual(cli.resolve_iface(ctx), "wlan0")

    def test_version(self):
        code, out = self.run_cli(["version"])
        self.assertEqual(code, 0)
        self.assertIn("WifiATK", out)

    def test_scan_demo_json(self):
        code, out = self.run_cli(["scan", "--demo", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out[out.index("{") :])
        self.assertTrue(payload["demo"])
        self.assertGreaterEqual(len(payload["networks"]), 4)

    def test_attack_dry_run(self):
        code, out = self.run_cli(
            [
                "attack",
                "--demo",
                "--bssid",
                "AA:BB:CC:11:22:01",
                "--mode",
                "brute",
                "--dry-run",
                "--yes",
                "--authorized",
            ]
        )
        self.assertEqual(code, 0)
        self.assertIn("Command", out)

    def test_attack_dry_run_defaults_to_wlan0(self):
        code, out = self.run_cli(
            [
                "attack",
                "--bssid",
                "AA:BB:CC:11:22:01",
                "--mode",
                "brute",
                "--dry-run",
                "--yes",
                "--authorized",
            ]
        )
        self.assertEqual(code, 0)
        self.assertIn("wlan0", out)
        self.assertIn("wps_pin", out)

    def test_pixie_dry_run_is_honest(self):
        code, out = self.run_cli(
            ["attack", "--bssid", "AA:BB:CC:11:22:01", "--mode", "pixie", "--dry-run", "--yes", "--authorized"]
        )
        self.assertEqual(code, 0)
        self.assertIn("pixiewps", out)

    def test_menu_requires_a_terminal(self):
        code, out = self.run_cli(["menu"])
        self.assertEqual(code, 1)
        self.assertIn("terminal", out)

    def test_attack_requires_terms_non_interactive(self):
        code, out = self.run_cli(
            ["attack", "--demo", "--bssid", "AA:BB:CC:11:22:01", "--mode", "pixie"]
        )
        self.assertEqual(code, 1)
        self.assertIn("Non-interactive", out)

    def test_root_wraps_command_with_su(self):
        with mock.patch("wifiatk.cli.is_root", return_value=False), mock.patch(
            "wifiatk.cli.shutil.which", return_value=None
        ), mock.patch("wifiatk.cli.su_binary", return_value="/system/bin/su"), mock.patch(
            "wifiatk.cli.subprocess.call", return_value=0
        ) as call:
            code, out = self.run_cli(["root", "version"])
        self.assertEqual(code, 0)
        argv = call.call_args[0][0]
        self.assertEqual(argv[0], "/system/bin/su")
        self.assertEqual(argv[1], "-c")
        self.assertIn("-m wifiatk version", argv[2])

    def test_root_checks_terms_before_escalation(self):
        with mock.patch("wifiatk.cli.is_root", return_value=False), mock.patch(
            "wifiatk.cli.guard.ensure_terms", return_value=True
        ) as ensure, mock.patch("wifiatk.cli.guard.confirm_ownership", return_value=True) as confirm, mock.patch(
            "wifiatk.cli.shutil.which", return_value=None
        ), mock.patch("wifiatk.cli.su_binary", return_value="/system/bin/su"), mock.patch(
            "wifiatk.cli.subprocess.call", return_value=0
        ) as call:
            code, out = self.run_cli(["root", "attack", "--bssid", "AA:BB:CC:11:22:01", "--mode", "pixie"])
        self.assertEqual(code, 0)
        ensure.assert_called_once()
        confirm.assert_called_once()
        command_line = call.call_args[0][0][2]
        self.assertNotIn("--yes", command_line)
        self.assertIn("--authorized", command_line)

    def test_root_audit_gets_authorized_and_terms(self):
        with mock.patch("wifiatk.cli.is_root", return_value=False), mock.patch(
            "wifiatk.cli.guard.ensure_terms", return_value=True
        ) as ensure, mock.patch("wifiatk.cli.guard.confirm_ownership", return_value=True) as confirm, mock.patch(
            "wifiatk.cli.shutil.which", return_value=None
        ), mock.patch("wifiatk.cli.su_binary", return_value="/system/bin/su"), mock.patch(
            "wifiatk.cli.subprocess.call", return_value=0
        ) as call:
            code, out = self.run_cli(["root", "audit"])
        self.assertEqual(code, 0)
        ensure.assert_called_once()
        self.assertEqual(confirm.call_args[0][0], "all WPS networks")
        command_line = call.call_args[0][0][2]
        self.assertIn("audit", command_line)
        self.assertIn("--authorized", command_line)

    def test_config_show(self):
        code, out = self.run_cli(["config", "--show"])
        self.assertEqual(code, 0)
        self.assertIn("Settings", out)

    def test_help_list(self):
        code, out = self.run_cli(["help", "--list"])
        self.assertEqual(code, 0)
        self.assertIn("intro", out)

    def test_doctor_json(self):
        code, out = self.run_cli(["doctor", "--demo", "--json"])
        self.assertIn(code, (0, 1))
        payload = json.loads(out[out.index("{") :])
        self.assertIn("checks", payload)


    def test_choose_network_filters_non_wps_targets(self):
        class FakeUI:
            def __init__(self):
                self.warnings = []

            def t(self, key):
                return key

            def ask(self, *args, **kwargs):
                return "1"

            def err(self, message):
                raise AssertionError(message)

            def warn(self, message):
                self.warnings.append(message)

        ui = FakeUI()
        networks = [
            SimpleNamespace(ssid="NoWPS", bssid="aa:bb:cc:dd:ee:01", wps=False),
            SimpleNamespace(ssid="YesWPS", bssid="aa:bb:cc:dd:ee:02", wps=True),
        ]
        with mock.patch.object(cli, "print_network_table") as table:
            chosen = cli.choose_network(ui, networks)
        self.assertEqual(chosen.ssid, "YesWPS")
        table.assert_called_once_with(ui, [networks[1]])

    def test_choose_network_force_wps_includes_non_wps(self):
        class FakeUI:
            def t(self, key):
                return key

            def ask(self, prompt, default=""):
                return "1"

        networks = [
            SimpleNamespace(ssid="NoWPS", bssid="aa:bb:cc:dd:ee:01", wps=False),
            SimpleNamespace(ssid="YesWPS", bssid="aa:bb:cc:dd:ee:02", wps=True),
        ]
        with mock.patch.object(cli, "print_network_table") as table:
            chosen = cli.choose_network(FakeUI(), networks, force_wps=True)
        self.assertEqual(chosen.ssid, "NoWPS")
        table.assert_called_once_with(mock.ANY, networks)

    def test_audit_targets_force_wps_includes_non_wps(self):
        networks = [
            SimpleNamespace(wps=False, wps_locked=None, wps_version="", manufacturer="", signal=-50),
            SimpleNamespace(wps=True, wps_locked=False, wps_version="1.0", manufacturer="Realtek", signal=-60),
        ]
        self.assertEqual(len(cli._audit_targets(networks)), 1)
        self.assertEqual(len(cli._audit_targets(networks, force_wps=True)), 2)

    def test_choose_network_reports_no_wps_targets(self):
        class FakeUI:
            def __init__(self):
                self.warnings = []

            def t(self, key):
                return key

            def warn(self, message):
                self.warnings.append(message)

        ui = FakeUI()
        self.assertIsNone(cli.choose_network(ui, [SimpleNamespace(wps=False)]))
        self.assertIn("scan.no_wps_targets", ui.warnings)

if __name__ == "__main__":
    unittest.main()
