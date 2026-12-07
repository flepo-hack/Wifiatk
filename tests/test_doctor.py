import os
import tempfile
import unittest
from unittest import mock

from wifiatk import doctor
from wifiatk.engine import EngineInfo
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

    def test_apply_fixes_falls_back_to_full_pkg_upgrade(self):
        state = {"installed": False}
        commands = []

        def fake_which(name):
            if name == "python3.14":
                return "/data/data/com.termux/files/usr/bin/python3.14" if state["installed"] else None
            if name == "python3":
                return "/data/data/com.termux/files/usr/bin/python3"
            return None

        def fake_run(args, timeout=20, stdin_text=None, env=None):
            commands.append(list(args))
            if list(args) == ["pkg", "upgrade", "-y"]:
                state["installed"] = True
            return CommandResult(list(args), 0)

        def fake_probe(engine_dir, python, use_cache=True):
            return EngineInfo(dir=engine_dir, python=python, ok=state["installed"] and python.endswith("3.14"))

        with mock.patch.object(doctor, "is_termux", return_value=True), \
             mock.patch.object(doctor, "TOOLS", ()), \
             mock.patch.object(doctor, "which", side_effect=fake_which), \
             mock.patch.object(doctor, "run", side_effect=fake_run), \
             mock.patch.object(doctor.enginemod, "find_engine", return_value=EngineInfo(dir="/tmp/wifux")), \
             mock.patch.object(doctor.enginemod, "probe_engine", side_effect=fake_probe):
            messages = doctor.apply_fixes(assume_yes=True)

        self.assertIn(["pkg", "upgrade", "-y"], commands)
        self.assertTrue(any("engine Python set to" in message for message in messages))
        self.assertTrue(doctor.cfgmod.load_config()["python_cmd"].endswith("python3.14"))

    def test_apply_fixes_upgrades_termux_python_with_pkg(self):
        state = {"installed": False}
        commands = []

        def fake_which(name):
            if name == "python3.14":
                return "/data/data/com.termux/files/usr/bin/python3.14" if state["installed"] else None
            if name == "python3":
                return "/data/data/com.termux/files/usr/bin/python3"
            return None

        def fake_run(args, timeout=20, stdin_text=None, env=None):
            commands.append(list(args))
            if list(args) == ["pkg", "install", "-y", "python"]:
                state["installed"] = True
            return CommandResult(list(args), 0)

        def fake_probe(engine_dir, python, use_cache=True):
            return EngineInfo(dir=engine_dir, python=python, ok=state["installed"] and python.endswith("3.14"))

        with mock.patch.object(doctor, "is_termux", return_value=True), \
             mock.patch.object(doctor, "TOOLS", ()), \
             mock.patch.object(doctor, "which", side_effect=fake_which), \
             mock.patch.object(doctor, "run", side_effect=fake_run), \
             mock.patch.object(doctor.enginemod, "find_engine", return_value=EngineInfo(dir="/tmp/wifux")), \
             mock.patch.object(doctor.enginemod, "probe_engine", side_effect=fake_probe):
            messages = doctor.apply_fixes(assume_yes=True)

        self.assertIn(["pkg", "update", "-y"], commands)
        self.assertIn(["pkg", "install", "-y", "python"], commands)
        self.assertFalse(any("uv" in command for command in commands))
        self.assertTrue(any("engine Python set to" in message for message in messages))
        cfg = doctor.cfgmod.load_config()
        self.assertTrue(cfg["python_cmd"].endswith("python3.14"))


if __name__ == "__main__":
    unittest.main()
