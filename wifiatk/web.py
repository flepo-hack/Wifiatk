"""Local web dashboard for WifiATK.

The server binds to localhost by default. Every API call needs the random
session token printed at startup. Attack requests additionally require an
explicit ownership confirmation.
"""

import hmac
import json
import os
import secrets
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import __version__, guard, help_content
from . import config as cfgmod
from . import reports as reportsmod
from . import wps as wpsmod
from .system import (
    Network,
    choose_interface,
    demo_scan,
    is_root,
    is_termux,
    list_wireless_interfaces,
    scan_networks,
)

STATIC_DIR = Path(__file__).resolve().parent / "web"
TERMINAL_STATES = ("done", "error", "cancelled")


class Job:
    def __init__(self, job_id, target, mode, demo=False):
        self.id = job_id
        self.target = target
        self.mode = mode
        self.demo = demo
        self.status = "queued"
        self.lines = []
        self.exit_code = None
        self.command = ""
        self.started = time.time()
        self.finished = None
        self._lock = threading.Lock()

    def add(self, line):
        with self._lock:
            self.lines.append(line)

    def snapshot(self):
        with self._lock:
            return {
                "id": self.id,
                "target": self.target,
                "mode": self.mode,
                "demo": self.demo,
                "status": self.status,
                "exit_code": self.exit_code,
                "command": self.command,
                "started": self.started,
                "finished": self.finished,
                "lines": list(self.lines),
            }


class WebState:
    def __init__(self, cfg, demo=False, token=None, lang="en"):
        self.cfg = cfg
        self.demo = demo
        self.token = token or secrets.token_urlsafe(18)
        self.lang = lang or cfg.get("lang") or "en"
        self.jobs = {}
        self.jobs_lock = threading.Lock()
        self.attack_lock = threading.Lock()
        self.started = time.time()
        self.demo_delay = float(os.environ.get("WIFIATK_DEMO_SPEED", "0.18"))

    def new_job(self, target, mode):
        job = Job(secrets.token_hex(6), target, mode, demo=self.demo)
        with self.jobs_lock:
            self.jobs[job.id] = job
        return job

    def get_job(self, job_id):
        with self.jobs_lock:
            return self.jobs.get(job_id)

    def running(self):
        with self.jobs_lock:
            return any(job.status in ("queued", "running") for job in self.jobs.values())


def _auth_ok(state, handler):
    supplied = handler.headers.get("X-WifiATK-Token", "")
    if not supplied:
        query = parse_qs(urlparse(handler.path).query)
        supplied = (query.get("token") or [""])[0]
    return bool(supplied) and hmac.compare_digest(str(supplied), str(state.token))


class Handler(BaseHTTPRequestHandler):
    server_version = "WifiATK/" + __version__
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        if os.environ.get("WIFIATK_WEB_LOG"):
            super().log_message(fmt, *args)

    @property
    def state(self):
        return self.server.state

    def _headers(self, content_type="application/json", extra=None):
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'",
        )
        for key, value in (extra or {}).items():
            self.send_header(key, value)

    def _json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self._headers("application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _error(self, status, message, **extra):
        payload = {"error": message}
        payload.update(extra)
        self._json(status, payload)

    def _auth(self):
        if not _auth_ok(self.state, self):
            self._error(401, "unauthorized")
            return False
        return True

    def _body(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None
        if length <= 0 or length > 1024 * 1024:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None

    def _serve_file(self, name, content_type):
        path = STATIC_DIR / name
        try:
            data = path.read_bytes()
        except OSError:
            self._error(404, "not found")
            return
        self.send_response(200)
        self._headers(content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path in ("/", "/index.html"):
            self._serve_file("index.html", "text/html; charset=utf-8")
            return
        if path == "/style.css":
            self._serve_file("style.css", "text/css; charset=utf-8")
            return
        if path == "/app.js":
            self._serve_file("app.js", "application/javascript; charset=utf-8")
            return
        if path == "/api/health":
            self._json(200, {"ok": True, "version": __version__})
            return
        if not self._auth():
            return
        if path == "/api/status":
            self._json(200, self._status())
            return
        if path == "/api/scan":
            self._scan(parsed)
            return
        if path == "/api/reports":
            self._json(
                200,
                {
                    "reports": reportsmod.list_reports(),
                    "sessions": reportsmod.list_sessions(),
                    "cracked": reportsmod.load_cracked(),
                },
            )
            return
        if path == "/api/help":
            self._json(
                200,
                {
                    "lang": self.state.lang,
                    "sections": [
                        {
                            "id": section["id"],
                            "title": section["title"].get(self.state.lang) or section["title"]["en"],
                            "body": section["body"].get(self.state.lang) or section["body"]["en"],
                        }
                        for section in help_content.SECTIONS
                    ],
                },
            )
            return
        if path == "/api/config":
            self._json(
                200,
                {
                    "lang": self.state.cfg.get("lang"),
                    "iface": self.state.cfg.get("iface"),
                    "demo": self.state.demo,
                },
            )
            return
        if path.startswith("/api/jobs/"):
            self._job_get(path)
            return
        self._error(404, "not found")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if not self._auth():
            return
        if path == "/api/terms/accept":
            body = self._body()
            if body is None:
                self._error(400, "invalid json")
                return
            if not guard.confirmation_matches("", body.get("confirm", "")):
                self._error(400, "confirmation required")
                return
            cfgmod.accept_terms(self.state.cfg)
            self._json(200, {"accepted": True})
            return
        if path == "/api/config":
            body = self._body()
            if body is None:
                self._error(400, "invalid json")
                return
            if body.get("lang") in ("fi", "en"):
                self.state.lang = body["lang"]
                self.state.cfg["lang"] = body["lang"]
            if body.get("iface"):
                self.state.cfg["iface"] = str(body["iface"])
            cfgmod.save_config(self.state.cfg)
            self._json(200, {"ok": True, "lang": self.state.lang, "iface": self.state.cfg.get("iface")})
            return
        if path == "/api/attack":
            self._attack()
            return
        if path == "/api/shutdown":
            self._json(200, {"ok": True})
            threading.Thread(target=self.server.shutdown, daemon=True).start()
            return
        self._error(404, "not found")

    # ------------------------------------------------------------------

    def _status(self):
        interfaces = list_wireless_interfaces()
        iface = choose_interface(self.state.cfg.get("iface"), interfaces)
        if not iface and self.state.demo:
            iface = "wlan0"
        backend_state, backend_detail = wpsmod.backend_state(iface or "wlan0")
        return {
            "version": __version__,
            "demo": self.state.demo,
            "lang": self.state.lang,
            "root": is_root(),
            "termux": is_termux(),
            "interfaces": interfaces,
            "iface": iface,
            "engine": {
                "ok": backend_state == "ok",
                "state": backend_state,
                "dir": backend_detail,
                "python": "",
                "python_version": "",
                "version": "wpa_supplicant",
                "error": "" if backend_state == "ok" else backend_detail,
            },
            "terms_accepted": guard.terms_accepted(self.state.cfg),
            "running": self.state.running(),
        }

    def _scan(self, parsed):
        query = parse_qs(parsed.query)
        demo = self.state.demo or (query.get("demo") or ["0"])[0] in ("1", "true", "yes")
        iface = (query.get("iface") or [self.state.cfg.get("iface") or ""])[0]
        if not iface:
            interfaces = list_wireless_interfaces()
            iface = choose_interface(self.state.cfg.get("iface"), interfaces)
        if demo:
            result = demo_scan()
            self._json(200, {"iface": iface or "wlan0", **result.as_dict()})
            return
        if not iface:
            self._error(400, "no interface")
            return
        result = scan_networks(iface, timeout=int((query.get("timeout") or ["25"])[0]))
        self._json(200, {"iface": iface, **result.as_dict()})

    def _job_get(self, path):
        parts = path.strip("/").split("/")
        if len(parts) < 3:
            self._error(404, "not found")
            return
        job_id = parts[2]
        job = self.state.get_job(job_id)
        if not job:
            self._error(404, "job not found")
            return
        if len(parts) >= 4 and parts[3] == "stream":
            self._stream(job)
            return
        self._json(200, job.snapshot())

    def _stream(self, job):
        self.send_response(200)
        self._headers("text/event-stream; charset=utf-8", {"Connection": "keep-alive", "X-Accel-Buffering": "no"})
        self.end_headers()
        sent = 0
        try:
            while True:
                snapshot = job.snapshot()
                lines = snapshot["lines"]
                for line in lines[sent:]:
                    self.wfile.write(("data: " + json.dumps(line, ensure_ascii=False) + "\n\n").encode("utf-8"))
                    self.wfile.flush()
                sent = len(lines)
                if snapshot["status"] in TERMINAL_STATES:
                    payload = {
                        "status": snapshot["status"],
                        "exit_code": snapshot["exit_code"],
                        "command": snapshot["command"],
                    }
                    self.wfile.write(("event: done\ndata: " + json.dumps(payload) + "\n\n").encode("utf-8"))
                    self.wfile.flush()
                    break
                time.sleep(0.15)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _attack(self):
        body = self._body()
        if body is None:
            self._error(400, "invalid json")
            return
        if self.state.running():
            self._error(409, "another attack is already running")
            return
        if not self.state.demo and not guard.terms_accepted(self.state.cfg):
            self._error(403, "terms required", code="terms_required")
            return
        ssid = str(body.get("ssid") or "")
        bssid = str(body.get("bssid") or "")
        mode = str(body.get("mode") or "brute")
        confirm = str(body.get("confirm") or "")
        if mode not in wpsmod.MODES:
            self._error(400, "unknown mode")
            return
        if not guard.confirmation_matches(ssid, confirm):
            self._error(400, "authorization confirmation does not match")
            return
        iface = str(body.get("iface") or self.state.cfg.get("iface") or "")
        if not iface:
            interfaces = list_wireless_interfaces()
            iface = choose_interface(self.state.cfg.get("iface"), interfaces)
        if not iface and not self.state.demo:
            self._error(400, "no interface")
            return
        if not self.state.demo and not is_root():
            self._error(403, "root required", code="root_required")
            return

        options = body.get("options") or {}
        allowed = {
            "html_report",
            "report_format",
            "detailed_report",
            "json_output",
            "csv_output",
            "log_file",
            "check_vuln",
            "signal_analysis",
            "mac_changer",
            "pixie_force",
            "ignore_locks",
            "auto_vuln_list",
            "write_legacy",
            "delay",
            "lock_delay",
            "max_attempts",
            "m57_timeout",
            "timeout",
            "auto_signal",
            "auto_timeout",
            "auto_pin_timeout",
            "auto_reset",
        }
        clean = {key: value for key, value in options.items() if key in allowed}
        network = Network(bssid=bssid, ssid=ssid or "(hidden)")
        if body.get("dry_run"):
            command = wpsmod.dry_run_command(iface, network.bssid, mode, clean)
            self._json(200, {"dry_run": True, "command": command})
            return
        job = self.state.new_job(network.ssid, mode)

        if self.state.demo:
            job.command = "(demo) native WPS backend"
            threading.Thread(target=self._demo_job, args=(job, network, mode), daemon=True).start()
        else:
            threading.Thread(
                target=self._real_job,
                args=(job, iface, network, mode, clean),
                daemon=True,
            ).start()
        self._json(202, {"job_id": job.id, "demo": self.state.demo})

    def _demo_job(self, job, network, mode):
        job.status = "running"
        for line in wpsmod.demo_lines(network, mode):
            job.add(line)
            time.sleep(max(0.0, self.state.demo_delay))
        job.exit_code = 0
        job.status = "done"
        job.finished = time.time()

    def _real_job(self, job, iface, network, mode, options):
        job.status = "running"
        try:
            job.command = wpsmod.dry_run_command(iface, network.bssid, mode, options)
            job.add("[i] {}".format(job.command))
            if mode == "auto" and not network.bssid:
                scanned = scan_networks(iface)
                targets = [item for item in scanned.networks if item.wps]
                if not targets:
                    job.add("[!] no WPS networks found")
                    job.exit_code = 1
                    job.status = "error"
                    return
                result = None
                for target in targets:
                    job.add("[i] target: {} ({})".format(target.ssid or "(hidden)", target.bssid))
                    result = wpsmod.run_attack(iface, target, "brute", options, on_line=job.add)
                    if result.ok:
                        break
            else:
                result = wpsmod.run_attack(iface, network, mode, options, on_line=job.add)
            job.exit_code = 0 if result and result.ok else 1
            job.status = "done" if result and result.ok else "error"
            if result and result.report:
                job.add("[i] report: {}".format(result.report))
        except Exception as exc:  # keep the dashboard alive
            job.add("[X] {}".format(exc))
            job.exit_code = 1
            job.status = "error"
        finally:
            job.finished = time.time()


def create_server(cfg, host="127.0.0.1", port=8787, demo=False, token=None):
    state = WebState(cfg, demo=demo, token=token, lang=cfg.get("lang") or "en")
    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    server.state = state
    return server, state


def serve(cfg, host="127.0.0.1", port=8787, demo=False, open_browser=False, token=None, ui=None):
    server, state = create_server(cfg, host=host, port=port, demo=demo, token=token)
    actual_port = server.server_address[1]
    url = "http://{}:{}/?token={}".format("127.0.0.1" if host in ("0.0.0.0", "::") else host, actual_port, state.token)
    if ui:
        ui.title(ui.t("web.title"))
        ui.info(ui.t("web.starting"))
        ui.write("")
        ui.write(ui.paint("green", "  " + ui.t("web.url", url=url)))
        ui.hint(ui.t("web.token_hint"))
        if demo:
            ui.hint(ui.t("web.demo_note"))
        if host not in ("127.0.0.1", "localhost", "::1"):
            ui.warn(ui.t("web.remote_warning"))
        ui.write("")
        ui.hint("Ctrl+C stops the server.")
    else:
        print(url)
    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    if ui:
        ui.ok(ui.t("web.stopped"))
    return 0
