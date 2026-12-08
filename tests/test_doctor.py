import os
import tempfile
import unittest
from unittest import mock

from wifiatk import doctor, system
from wifiatk.system import CommandResult


class DoctorFixTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(os.environ, {"WIFIATK_HOME": self.tmp.name}, clear=False)
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_required_tools_skip_unavailable_reaver(self):
        names = {name for name, _ in doctor.TOOLS}
        self.assertNotIn("reaver", names)
        self.assertNotIn("wash", names)
        self.assertIn("rfkill", names)

    def test_apply_fixes_installs_missing_tools_one_by_one(self):
        commands = []

        def fake_which(name):
            return None if name == "rfkill" else "/usr/bin/" + name

        def fake_run(args, timeout=20, stdin_text=None, env=None):
            commands.append(list(args))
            return CommandResult(list(args), 0)

        with mock.patch.object(doctor, "is_termux", return_value=True), \
             mock.patch.object(doctor, "TOOLS", (("rfkill", "rfkill"), ("ip", "ip"))), \
             mock.patch.object(doctor, "which", side_effect=fake_which), \
             mock.patch.object(doctor, "run", side_effect=fake_run):
            messages = doctor.apply_fixes(assume_yes=True)

        self.assertIn(["/usr/bin/pkg", "install", "-y", "util-linux"], commands)
        self.assertFalse(any("python" in command for command in commands))
        self.assertTrue(any("util-linux" in message for message in messages))

    def test_apply_fixes_installs_root_repo_for_wpa_supplicant(self):
        commands = []

        def fake_which(name):
            if name == "pkg":
                return "/data/data/com.termux/files/usr/bin/pkg"
            return None if name == "wpa_cli" else "/usr/bin/" + name

        def fake_run(args, timeout=20, stdin_text=None, env=None):
            commands.append(list(args))
            return CommandResult(list(args), 0)

        with mock.patch.object(doctor, "is_termux", return_value=True), \
             mock.patch.object(doctor, "TOOLS", (("wpa_cli", "wpa_cli"),)), \
             mock.patch.object(doctor, "which", side_effect=fake_which), \
             mock.patch.object(doctor, "run", side_effect=fake_run):
            doctor.apply_fixes(assume_yes=True)

        pkg = "/data/data/com.termux/files/usr/bin/pkg"
        self.assertIn([pkg, "install", "-y", "root-repo"], commands)
        self.assertIn([pkg, "update", "-y"], commands)
        self.assertIn([pkg, "install", "-y", "wpa-supplicant"], commands)

    def test_which_falls_back_to_termux_prefix(self):
        with tempfile.TemporaryDirectory() as prefix:
            binary = os.path.join(prefix, "bin", "wpa_cli")
            os.makedirs(os.path.dirname(binary))
            with open(binary, "w", encoding="utf-8") as handle:
                handle.write("#!/bin/sh\n")
            os.chmod(binary, 0o755)
            with mock.patch.dict(os.environ, {"PREFIX": prefix}, clear=False), \
                 mock.patch.object(system.shutil, "which", return_value=None):
                self.assertEqual(system.which("wpa_cli"), binary)

if __name__ == "__main__":
    unittest.main()
