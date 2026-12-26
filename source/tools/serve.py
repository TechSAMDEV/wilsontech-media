"""Local preview of public/ that behaves like Vercel: clean URLs, 404.html, redirects and headers from vercel.json.
Usage: python -I tools/serve.py [port]   (binds 127.0.0.1 only)"""
import json, re, sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
CFG = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))


def pattern(src):
    rx = re.sub(r":(\w+)\*", r"(?P<\1>.*)", src)
    rx = re.sub(r":(\w+)", r"(?P<\1>[^/]+)", rx)
    return re.compile("^" + rx + "$")


REDIRECTS = [(pattern(r["source"]), r["destination"]) for r in CFG.get("redirects", [])]
HEADERS = [(re.compile("^" + h["source"].replace("(.*)", ".*") + "$"), h["headers"]) for h in CFG.get("headers", [])]


class H(SimpleHTTPRequestHandler):
    def end_headers(self):
        path = self.path.split("?")[0]
        for rx, hs in HEADERS:
            if rx.match(path):
                for h in hs:
                    self.send_header(h["key"], h["value"])
        super().end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        for rx, dest in REDIRECTS:
            m = rx.match(path)
            if m:
                d = dest
                for k, v in m.groupdict().items():
                    d = d.replace(":" + k, v)
                self.send_response(308); self.send_header("Location", d); self.end_headers(); return
        if path.endswith(".html"):
            self.send_response(308); self.send_header("Location", path[:-5] or "/"); self.end_headers(); return
        if path != "/" and path.endswith("/"):
            self.send_response(308); self.send_header("Location", path.rstrip("/")); self.end_headers(); return
        f = PUB / path.lstrip("/")
        if path == "/":
            self.path = "/index.html"
        elif not f.is_file() and (PUB / (path.lstrip("/") + ".html")).is_file():
            self.path = path + ".html"
        elif not f.is_file():
            body = (PUB / "404.html").read_bytes()
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        return super().do_GET()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5178
    ThreadingHTTPServer(("127.0.0.1", port), partial(H, directory=str(PUB))).serve_forever()
