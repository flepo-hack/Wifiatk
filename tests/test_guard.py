import os
import tempfile
import unittest
from unittest import mock

from wifiatk import config, guard


class GuardTests(unittest.TestCase):
    def test_confirmation_matches(self):
        self.assertTrue(guard.confirmation_matches("Koti_5G", "koti_5g"))
        self.assertTrue(guard.confirmation_matches("Koti_5G", "OWN"))
        self.assertTrue(guard.confirmation_matches("Koti_5G", "omistan"))
        self.assertFalse(guard.confirmation_matches("Koti_5G", "other"))
        self.assertFalse(guard.confirmation_matches("", "something"))

    def test_terms_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, {"WIFIATK_HOME": tmp}, clear=False):
                cfg = config.load_config()
                self.assertFalse(guard.terms_accepted(cfg))
                config.accept_terms(cfg)
                self.assertTrue(guard.terms_accepted(config.load_config()))


if __name__ == "__main__":
    unittest.main()
