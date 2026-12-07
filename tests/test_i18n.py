import os
import unittest
from unittest import mock

from wifiatk.i18n import DEFAULT_LANG, LANGUAGES, STRINGS, detect_lang, translate


class I18nTests(unittest.TestCase):
    def test_every_key_has_both_languages(self):
        for key, entry in STRINGS.items():
            for lang in LANGUAGES:
                self.assertIn(lang, entry, "{} missing {}".format(key, lang))
                self.assertTrue(entry[lang].strip(), "{} is empty in {}".format(key, lang))

    def test_translate_known_and_unknown(self):
        self.assertEqual(translate("app.yes", "fi"), "kyllä")
        self.assertEqual(translate("does.not.exist", "fi"), "does.not.exist")

    def test_translate_formats(self):
        text = translate("scan.found", "en", count=3, wps=2)
        self.assertIn("3", text)
        self.assertIn("2", text)

    def test_detect_lang(self):
        with mock.patch.dict(os.environ, {"LANG": "fi_FI.UTF-8"}, clear=False):
            self.assertEqual(detect_lang(None), "fi")
        with mock.patch.dict(os.environ, {"LANG": "en_US.UTF-8"}, clear=False):
            self.assertEqual(detect_lang(None), "en")
        with mock.patch.dict(os.environ, {"LANG": ""}, clear=False):
            self.assertEqual(detect_lang("fi"), "fi")
        self.assertEqual(DEFAULT_LANG, "en")


if __name__ == "__main__":
    unittest.main()
