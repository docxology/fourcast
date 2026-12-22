"""Loopback HTTP transport. Never expose OBS credentials or a generic RPC endpoint."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import secrets
import threading
import time
from pathlib import Path

from .console import Refused
from . import year
from .solar_status import wind_status
from .kits import (
    EXAMPLES, INSTITUTE_SCREENING, MEDIA, catalog, institute_kit, institute_lecture_kit,
    library_zip, solar_kit,
)


ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/year.css": ("year.css", "text/css"),
    "/year.js": ("year.js", "text/javascript"),
    "/review.js": ("review.js", "text/javascript"),
    "/desk.css": ("desk.css", "text/css"),
    "/mark.svg": ("mark.svg", "image/svg+xml"),
    **{"/" + name: (name, "text/javascript") for name in
       ("desk.js", "icons.js", "rundown.js", "crop.js", "mixer.js", "workspace.js", "bundles.mjs",
        "session.js", "media.mjs", "panels.mjs", "logbook.mjs", "handoff.mjs", "levels.mjs", "tools.js")},
    **{f"/examples/{name}.json": (f"examples/{name}.json", "application/json")
       for name in EXAMPLES},
}

INSTITUTE_LECTURE_ASSETS = {
    "/aii-2026/lecture-guide.html": "text/html; charset=utf-8",
    "/aii-2026/lecture.json": "application/json",
    "/aii-2026/modules.json": "application/json",
    f"/aii-2026/{INSTITUTE_SCREENING}.json": "application/json",
}


class Server(ThreadingHTTPServer):
    # A cold browser can request the entire module graph at the same time.
    request_queue_size = 64

    def __init__(self, console, port=0, *, launch=None, solar=None, review=None):
        self.review = review
        self.solar = solar
        self.launch = launch
        self.console = console
        self.lock = threading.Lock()
        self.tickets = {}
        self.token = secrets.token_urlsafe(32)
        super().__init__(("127.0.0.1", port), Handler)
        self.host = f"127.0.0.1:{self.server_port}"
        self.origin = "http://" + self.host

    def launch_url(self):
        return self.origin + "/#" + self.token


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def log_message(self, *args):
        # Skip paths, browser tokens, user-provided source names and payloads.
        pass

    def reply(self, status, body, mime="application/json"):
        try:
            data = body if isinstance(body, bytes) else json.dumps(body, allow_nan=False).encode()
        except (ValueError, TypeError, RecursionError, OverflowError):
            # A malformed reading must not close the connection without a response.
            status, data = 503, b'{"error":"Reading unavailable. Check OBS."}'
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'self'; connect-src 'self'; "
                         "media-src blob:; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; "
                         "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        if self.headers.get("Host") != self.server.host:
            return self.reply(404, {})
        if self.server.review and self.path == "/review-stage":
            page = year.deck_html(year.edition()).replace("</html>", '<script src="/review.js"></script></html>')
            return self.reply(200, page.encode(), "text/html; charset=utf-8")
        if self.path == "/review-2026":
            html = year.deck_html(year.edition())
            return self.reply(200, html.encode(), "text/html; charset=utf-8")
        if self.path in ("/aii-2026/watch-list.html", "/aii-2026/host-guide.html", "/aii-2026/cue-slates.html"):
            name = self.path.rsplit("/", 1)[1]
            return self.reply(200, institute_kit()[name].encode(), "text/html; charset=utf-8")
        if self.path in INSTITUTE_LECTURE_ASSETS:
            name = self.path.rsplit("/", 1)[1]
            content = institute_lecture_kit()[name]
            if isinstance(content, str):
                content = content.encode()
            return self.reply(200, content, INSTITUTE_LECTURE_ASSETS[self.path])
        if self.path == "/catalog.json":
            return self.reply(200, catalog())
        if self.path == "/kits/library.zip":
            return self.reply(200, library_zip(), "application/zip")
        for key in EXAMPLES:
            if self.path == f"/fork/{key}.zip":
                return self.reply(200, library_zip(key), "application/zip")
        if self.path == "/kits/synthobs.zip":
            return self.reply(200, solar_kit(), "application/zip")
        if self.path == "/kits/synthobs.jpg":
            return self.reply(200, (MEDIA / "opening.jpg").read_bytes(), "image/jpeg")
        if self.path not in ASSETS:
            return self.reply(404, {})
        name, mime = ASSETS[self.path]
        self.reply(200, (Path(__file__).parent / "static" / name).read_bytes(), mime)

    def acquire_console(self):
        # Both switching surfaces share the same bounded admission window.
        return self.server.lock.acquire(timeout=.55)

    def review_step(self, data):
        s = self.server
        if not self.acquire_console():
            return self.reply(429, {"error": "Desk busy. Check the monitors."})
        before = s.console.write_count
        try:
            if self.path == "/review-probe":
                result = s.review.probe(s.console, data)
            else:
                s.tickets.clear()
                result = s.review.present(s.console, data)
        except Refused as exc:
            if before == s.console.write_count:
                return self.reply(409, {"error": str(exc)})
            return self.reply(503, {"error": "Step unconfirmed. Inspect both pictures in OBS."})
        except Exception:
            s.tickets.clear()
            s.review.pending = None
            s.console.link.reset()
            return self.reply(503, {"error": "Step unconfirmed. Check OBS and the artwork."})
        finally:
            s.lock.release()
        self.reply(200, result)

    def do_POST(self):
        stage = self.server.review and self.path in ("/review-probe", "/review-step")
        key = self.server.review.key if stage else self.server.token
        if (self.headers.get("Host") != self.server.host
                or self.headers.get("Origin") != self.server.origin
                or not secrets.compare_digest(self.headers.get("X-Review-Key" if stage else "X-Desk-Key", "").encode(), key.encode())):
            return self.reply(403, {"error": "Open the window from the local launcher."})
        if not stage and self.path not in ("/state", "/meters", "/snapshot", "/action", "/launch", "/lesson"):
            return self.reply(404, {})
        try:
            length = int(self.headers.get("Content-Length", ""))
            if not 0 < length <= 8192 or self.headers.get_content_type() != "application/json":
                raise ValueError
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError
        except (ValueError, RecursionError):
            return self.reply(400, {"error": "Invalid request."})
        if stage:
            return self.review_step(data)
        if self.path == "/launch":
            return self.reply(200, self.server.launch)
        console = self.server.console
        if self.path == "/lesson":
            types = {"lesson.mp4": "video/mp4", "captions.vtt": "text/vtt", "poster.jpg": "image/jpeg"}
            name = data.get("name")
            if (not isinstance(name, str) or name not in types or console.mode != "rehearsal"
                    or not console.lesson):
                return self.reply(404, {})
            try:
                return self.reply(200, console.lesson.content(name), types[name])
            except (OSError, ValueError):
                return self.reply(409, {"error": "Check the original lesson pack and relaunch."})
        if self.path == "/meters":
            return self.reply(200, console.link.meters())
        # Never queue a delayed operator action while a transition or a slow
        # screenshot is pending. Clients must refresh after any conflict.
        if not self.acquire_console():
            return self.reply(429, {"error": "OBS is busy. Recheck the monitors."})
        writes_before = console.write_count
        try:
            if self.path == "/snapshot":
                result = console.snapshot(data)
            else:
                advisory = None
                if self.path == "/action":
                    issued = self.server.tickets.pop(data.get("ticket"), None)
                    if not issued or issued[0] != data.get("guard") or time.monotonic() - issued[1] > 5:
                        raise Refused("Command expired. Check the desk and try again.")
                    self.server.tickets.clear()
                    advisory = console.dispatch(data)
                result = console.state()
                if advisory:
                    result["advisory"] = advisory
                if self.server.solar is not None:
                    result["solar"] = wind_status(self.server.solar)
                result["hasLaunch"] = bool(self.server.launch)
                if self.server.review:
                    result["reviewKey"] = self.server.review.key
                    last = self.server.review.last
                    if last and not result["lock"] and result["program"] == self.server.review.scenes[last["cue"]-1]:
                        result["lastCard"] = self.server.review.cards[last["i"]].get("number")
                now = time.monotonic()
                tickets = self.server.tickets
                for key, (guard, at) in list(tickets.items()):
                    if now - at > 5 or guard != result["guard"] or len(tickets) >= 24:
                        del tickets[key]
                result["ticket"] = secrets.token_urlsafe(20)
                # Serialize before admitting the next ticket. A failed readback
                # cannot establish that an action failed or is safe to repeat.
                try:
                    encoded = json.dumps(result, allow_nan=False).encode()
                except (TypeError, ValueError, RecursionError, OverflowError):
                    tickets.clear()
                    message = ("Command unconfirmed. Check OBS before retrying."
                               if self.path == "/action" else "Reading unavailable. Check OBS.")
                    return self.reply(503, {"error": message})
                tickets[result["ticket"]] = (result["guard"], now)
                result = encoded
        except Refused as exc:
            if self.path in ("/state", "/snapshot") or console.write_count != writes_before:
                self.server.tickets.clear()
            if console.write_count != writes_before:
                return self.reply(503, {"error": "Command unconfirmed. Check OBS before retrying."})
            return self.reply(409, {"error": str(exc)})
        except (TypeError, KeyError, AttributeError, IndexError, ValueError):
            self.server.tickets.clear()
            if self.path == "/action":
                return self.reply(503, {"error": "Command unconfirmed. Check OBS before retrying."})
            return self.reply(400, {"error": "Check request values and OBS configuration."})
        except Exception:
            self.server.tickets.clear()
            console.link.reset()
            message = ("Command unconfirmed. Check OBS before retrying." if self.path == "/action"
                       else "OBS unavailable. Check OBS and its WebSocket server.")
            return self.reply(503, {"error": message})
        finally:
            self.server.lock.release()
        self.reply(200, result)
