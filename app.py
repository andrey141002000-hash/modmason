"""ModMason Studio - local web app for Fabric modding automation.

Run:  python app.py   (or double-click "ModMason Studio.bat")
Then open http://127.0.0.1:8765
"""
import json
import os
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modmason import studio, scaffold  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(ROOT, "web")
PORT = int(os.environ.get("MODMASON_PORT", "8765"))


def _donor(workspace: str):
    for cand in ("echo-hunt-mod", "abyss-elevator-mod", "worm-mutation-mod", "shattered-signals"):
        p = os.path.join(workspace, cand)
        if os.path.exists(os.path.join(p, "gradlew.bat")):
            return p
    return None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _file(self, rel):
        path = os.path.normpath(os.path.join(WEB, rel))
        if not path.startswith(WEB) or not os.path.isfile(path):
            return self._send(404, {"error": "not found"})
        ctype = "text/html; charset=utf-8" if path.endswith(".html") else \
                "application/javascript; charset=utf-8" if path.endswith(".js") else \
                "text/css; charset=utf-8" if path.endswith(".css") else "application/octet-stream"
        with open(path, "rb") as f:
            self._send(200, f.read(), ctype)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            return self._file("index.html")
        if path.startswith("/web/"):
            return self._file(path[5:])
        if path == "/api/doctor":
            from urllib.parse import urlparse, parse_qs
            q = parse_qs(urlparse(self.path).query)
            ws = q.get("workspace", [studio.default_workspace()])[0]
            return self._send(200, studio.doctor(ws))
        return self._send(404, {"error": "unknown route"})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length else b"{}"
            data = json.loads(raw.decode("utf-8") or "{}")
        except Exception as e:
            return self._send(400, {"ok": False, "error": f"bad json: {e}"})

        try:
            if self.path == "/api/scaffold":
                ws = data.get("workspace") or studio.default_workspace()
                mod_id = (data.get("modId") or "mymod").strip().lower()
                name = data.get("name") or mod_id
                pkg = (data.get("pkg") or f"com.{mod_id.replace('-', '')}").strip()
                target = data.get("target") or os.path.join(ws, mod_id + "-mod")
                info = scaffold.scaffold(
                    target, mod_id, name, pkg,
                    item=data.get("item") or "ruby",
                    block=data.get("block") or "ruby_block",
                    item_color=data.get("itemColor") or "#e040fb",
                    block_color=data.get("blockColor") or "#7b1fa2",
                    donor=_donor(ws),
                    preset=data.get("preset") or "classic")
                return self._send(200, {"ok": True, **info})

            if self.path == "/api/texture":
                res = studio.export_texture(
                    data["project"], data.get("kind", "item"), data.get("name", "tex"),
                    data.get("primary", "#888888"), data.get("secondary", ""),
                    data.get("accent", ""), data.get("eye", ""),
                    data.get("langRu", ""), data.get("langEn", ""))
                return self._send(200, {"ok": True, **res})

            if self.path == "/api/build":
                res = studio.build_project(data["project"])
                return self._send(200, {"ok": res["success"], **res})

            return self._send(404, {"ok": False, "error": "unknown route"})
        except Exception as e:
            return self._send(500, {"ok": False, "error": f"{e.__class__.__name__}: {e}"})


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print("ModMason Studio running at", url)
    print("Workspace:", studio.default_workspace())
    try:
        webbrowser.open(url)
    except Exception:
        pass
    srv.serve_forever()


if __name__ == "__main__":
    main()
