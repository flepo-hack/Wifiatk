import os
import tempfile
import unittest
from unittest import mock

from wifiatk import doctor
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

        self.assertIn(["pkg", "install", "-y", "util-linux"], commands)
        self.assertFalse(any("python" in command for command in commands))
        self.assertTrue(any("pkg install util-linux" in message for message in messages))

if __name__ == "__main__":
    unittest.main()
