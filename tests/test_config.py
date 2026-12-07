import os
import tempfile
import unittest
from unittest import mock

from wifiatk import config


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(os.environ, {"WIFIATK_HOME": self.tmp.name}, clear=False)
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_defaults_and_roundtrip(self):
        cfg = config.load_config()
        self.assertFalse(cfg["accepted_terms"])
        cfg["iface"] = "wlan1"
        config.save_config(cfg)
        loaded = config.load_config()
        self.assertEqual(loaded["iface"], "wlan1")
        self.assertTrue(config.config_path().exists())

    def test_accept_and_reset_terms(self):
        cfg = config.load_config()
        config.accept_terms(cfg)
        self.assertTrue(config.load_config()["accepted_terms"])
        config.reset_terms()
        self.assertFalse(config.load_config()["accepted_terms"])

    def test_corrupt_config_is_ignored(self):
        config.ensure_dirs()
        config.config_path().write_text("{not json", encoding="utf-8")
        cfg = config.load_config()
        self.assertIn("accepted_terms", cfg)
        self.assertFalse(cfg["accepted_terms"])

    def test_ensure_dirs(self):
        config.ensure_dirs()
        for path in (config.config_dir(), config.data_dir(), config.log_dir(), config.reports_dir()):
            self.assertTrue(path.is_dir())


if __name__ == "__main__":
    unittest.main()
