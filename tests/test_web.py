import json
import os
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from unittest import mock

from wifiatk import config, web


class WebTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(os.environ, {"WIFIATK_HOME": self.tmp.name}, clear=False)
        self.env.start()
        cfg = config.default_config()
        cfg["lang"] = "en"
        self.server, self.state = web.create_server(cfg, host="127.0.0.1", port=0, demo=True, token="testtoken")
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        time.sleep(0.1)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.env.stop()
        self.tmp.cleanup()

    def request(self, path, method="GET", data=None, token="testtoken"):
        url = "http://127.0.0.1:{}{}".format(self.port, path)
        body = json.dumps(data).encode("utf-8") if data is not None else None
        request = urllib.request.Request(url, data=body, method=method)
        if token:
            request.add_header("X-WifiATK-Token", token)
        if body is not None:
            request.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_auth_required(self):
        status, payload = self.request("/api/status", token="")
        self.assertEqual(status, 401)
        self.assertEqual(payload["error"], "unauthorized")

    def test_status_and_scan(self):
        status, payload = self.request("/api/status")
        self.assertEqual(status, 200)
        self.assertTrue(payload["demo"])
        self.assertEqual(payload["iface"], "wlan0")

        status, payload = self.request("/api/scan")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(len(payload["networks"]), 4)
        self.assertTrue(payload["demo"])

    def test_attack_requires_confirmation(self):
        status, payload = self.request(
            "/api/attack",
            method="POST",
            data={"bssid": "AA:BB:CC:11:22:01", "ssid": "Koti_5G", "mode": "pixie", "confirm": "wrong"},
        )
        self.assertEqual(status, 400)

    def test_demo_attack_job(self):
        status, payload = self.request(
            "/api/attack",
            method="POST",
            data={"iface": "wlan0", "bssid": "AA:BB:CC:11:22:01", "ssid": "Koti_5G", "mode": "brute", "confirm": "OWN"},
        )
        self.assertEqual(status, 202)
        job_id = payload["job_id"]
        deadline = time.time() + 6
        job = {}
        while time.time() < deadline:
            status, job = self.request("/api/jobs/{}".format(job_id))
            if job.get("status") in ("done", "error"):
                break
            time.sleep(0.1)
        self.assertEqual(job.get("status"), "done")
        self.assertTrue(any("CRACKED" in line for line in job.get("lines", [])))

    def test_real_attack_requires_terms_and_root(self):
        self.state.demo = False
        status, payload = self.request(
            "/api/attack",
            method="POST",
            data={"iface": "wlan0", "bssid": "AA:BB:CC:11:22:01", "ssid": "Koti_5G", "mode": "brute", "confirm": "OWN"},
        )
        self.assertEqual(status, 403)
        self.assertEqual(payload.get("code"), "terms_required")
        self.request("/api/terms/accept", method="POST", data={"confirm": "OWN"})
        status, payload = self.request(
            "/api/attack",
            method="POST",
            data={"iface": "wlan0", "bssid": "AA:BB:CC:11:22:01", "ssid": "Koti_5G", "mode": "brute", "confirm": "OWN"},
        )
        self.assertEqual(status, 403)
        self.assertEqual(payload.get("code"), "root_required")

    def test_terms_and_config(self):
        status, payload = self.request("/api/terms/accept", method="POST", data={"confirm": "OWN"})
        self.assertEqual(status, 200)
        self.assertTrue(payload["accepted"])
        status, payload = self.request("/api/config", method="POST", data={"lang": "fi", "iface": "wlan9"})
        self.assertEqual(status, 200)
        self.assertEqual(payload["lang"], "fi")
        self.assertEqual(payload["iface"], "wlan9")


if __name__ == "__main__":
    unittest.main()
