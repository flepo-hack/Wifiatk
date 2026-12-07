import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from wifiatk import engine
from wifiatk.system import Network


class EngineTests(unittest.TestCase):
    def test_build_args_pixie(self):
        args = engine.build_args("pixie", "wlan0", "AA:BB:CC:DD:EE:FF", {"html_report": True})
        self.assertEqual(args[:5], ["-i", "wlan0", "-b", "AA:BB:CC:DD:EE:FF", "-K"])
        self.assertIn("--dts", args)
        self.assertIn("--handle-rfkill", args)
        self.assertIn("--html-report", args)

    def test_build_args_brute_options(self):
        args = engine.build_args(
            "brute",
            "wlan1",
            "aa:bb:cc:dd:ee:ff",
            {
                "mac_changer": True,
                "ignore_locks": True,
                "delay": 3,
                "max_attempts": 10,
                "extra": ["--verbose"],
            },
        )
        self.assertIn("-B", args)
        self.assertIn("-M", args)
        self.assertIn("-L", args)
        self.assertIn("-d", args)
        self.assertIn("3", args)
        self.assertIn("-g", args)
        self.assertIn("10", args)
        self.assertEqual(args[-1], "--verbose")

    def test_build_args_auto(self):
        args = engine.build_args("auto", "wlan0", None, {"auto_signal": -80, "auto_reset": True})
        self.assertIn("--auto", args)
        self.assertIn("--auto-signal", args)
        self.assertIn("-80", args)
        self.assertIn("--auto-reset", args)
        self.assertNotIn("-b", args)

    def test_build_args_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            engine.build_args("nope", "wlan0")
        with self.assertRaises(ValueError):
            engine.build_args("pixie", "")

    def test_shell_command_quotes_spaces(self):
        info = engine.EngineInfo(dir="/tmp", main="/tmp/main.py", python="/usr/bin/python3")
        command = engine.shell_command(info, ["-i", "wlan 0"])
        self.assertIn("'wlan 0'", command)

    def test_demo_attack_lines(self):
        net = Network(bssid="aa:bb:cc:dd:ee:ff", ssid="Demo")
        lines = engine.demo_attack_lines(net, "pixie")
        self.assertTrue(any("WPS PIN" in line for line in lines))
        self.assertTrue(any("CRACKED" in line for line in lines))

    def test_probe_fake_engine(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.py").write_text(
                "print('WiFuX fake')\nprint('usage: main.py [-h]')\n", encoding="utf-8"
            )
            with mock.patch.dict(os.environ, {"WIFIATK_HOME": str(root / "home")}, clear=False):
                info = engine.probe_engine(str(root), sys.executable, use_cache=False)
            self.assertTrue(info.ok)
            self.assertEqual(info.version, "")

    def test_find_engine_dir_honours_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.py").write_text("print('x')\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"WIFIATK_ENGINE": str(root)}, clear=False):
                self.assertEqual(engine.find_engine_dir(), str(root))


if __name__ == "__main__":
    unittest.main()
