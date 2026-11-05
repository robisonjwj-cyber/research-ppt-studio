import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from studio import CATALOG, PALETTES, FIELDS, LIMITS, compose, svg, pptx_bytes
from examples import ensure_examples

ROOT = Path(__file__).resolve().parent
PPTX = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
STATIC = {"/": ("index.html","text/html"), "/index.html": ("index.html","text/html"),
          "/app.js": ("app.js","text/javascript"), "/style.css": ("style.css","text/css"),
          "/reconstructions.html": ("reconstructions.html","text/html"),
          "/reconstructions.js": ("reconstructions.js","text/javascript")}

class Handler(BaseHTTPRequestHandler):
    def send(self, body, media, status=200, name=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", media)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        if name:
            self.send_header("Content-Disposition", f'attachment; filename="{name}"')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path).path
        if url in STATIC:
            name, media = STATIC[url]
            self.send((ROOT/name).read_bytes(), media+"; charset=utf-8")
        elif url == "/catalog":
            self.send(json.dumps(dict(templates=CATALOG, palettes=PALETTES, fields=FIELDS, limits=LIMITS,
                                      thumbnails={t["id"]:{p:svg(compose(t["id"],p,{})) for p in PALETTES}
                                                  for t in CATALOG})), "application/json")
        elif url == "/reconstructions/catalog.json":
            catalog_file = ROOT / "reconstructions/catalog.json"
            catalog = json.loads(catalog_file.read_text(encoding="utf8")) if catalog_file.is_file() else ensure_examples(ROOT)
            catalog["bundle"] = (ROOT / "reconstructions/all-layouts.zip").is_file()
            native_file = ROOT / "native_templates/catalog.json"
            if native_file.is_file():
                native = json.loads(native_file.read_text(encoding="utf8"))
                catalog["items"].extend(native["items"])
                catalog["groups"] = native["groups"]
            self.send(json.dumps(catalog), "application/json")
        elif re.fullmatch(r"/native/native-\d{2}(?:-\d{3})?\.(webp|pptx)",url):
            asset = ROOT / "native_templates" / url.rsplit("/",1)[1]
            if asset.is_file():
                self.send(asset.read_bytes(),PPTX if asset.suffix==".pptx" else "image/webp",
                          name=asset.name if asset.suffix==".pptx" else None)
            else:
                self.send("文件不存在", "text/plain; charset=utf-8", 404)
        elif re.fullmatch(r"/examples/[a-z0-9-]+\.(svg|pptx)",url):
            asset = ROOT / "generated" / url.rsplit("/",1)[1]
            if asset.is_file():
                self.send(asset.read_bytes(), PPTX if asset.suffix==".pptx" else "image/svg+xml",
                          name=asset.name if asset.suffix==".pptx" else None)
            else:
                self.send("文件不存在", "text/plain; charset=utf-8", 404)
        elif re.fullmatch(r"/reconstructions/(all-layouts\.zip|\d{2}_\d{2}-\d(?:-render)?\.(webp|pptx))",url):
            asset = ROOT / url.lstrip("/")
            if asset.is_file():
                media = {".webp":"image/webp", ".json":"application/json", ".pptx":PPTX,
                         ".zip":"application/zip"}[asset.suffix]
                self.send(asset.read_bytes(), media, name=asset.name if asset.suffix in (".pptx",".zip") else None)
            else:
                self.send("文件不存在", "text/plain; charset=utf-8", 404)
        else:
            self.send("页面不存在", "text/plain; charset=utf-8", 404)

    def do_POST(self):
        url = urlsplit(self.path).path
        if url not in ("/preview","/export"):
            self.send("页面不存在", "text/plain; charset=utf-8", 404)
            return
        if self.headers.get_content_type() != "application/json":
            self.send("需要 JSON 请求", "text/plain; charset=utf-8", 415)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 65536:
                raise ValueError("请求大小无效。")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict) or not isinstance(data.get("template"), str) or not isinstance(data.get("palette"), str):
                raise ValueError("请求格式无效。")
            shapes = compose(data["template"], data["palette"], data.get("fields", {}))
        except ValueError as exc:
            self.send(str(exc), "text/plain; charset=utf-8", 400)
            return
        if url == "/preview":
            self.send(svg(shapes), "image/svg+xml; charset=utf-8")
        else:
            self.send(pptx_bytes(shapes), PPTX, name=data["template"]+".pptx")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8767)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}/index.html"
        print(url, flush=True)
        if args.open:
            import webbrowser
            webbrowser.open(url)
        server.serve_forever()
