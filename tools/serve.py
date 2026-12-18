"""Dev server for BREACHLINE: serves the project folder on localhost and lets
the converters in tools/ save their output (PUT /assets/{chars,props,guns}/<name>.glb only).
Run from anywhere:  python3 tools/serve.py [port]   (default 8765)"""
import http.server, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE = re.compile(r'^/assets/(chars|props|guns)/[A-Za-z0-9_-]+\.glb$')

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def do_PUT(self):
        path = self.path.split('?')[0]
        size = int(self.headers.get('Content-Length', 0))
        if not SAVE.match(path) or size > 200_000_000:
            self.send_error(403, 'only assets/{chars,props,guns}/*.glb can be saved')
            return
        data = self.rfile.read(size)
        os.makedirs(os.path.dirname(os.path.join(ROOT, path.lstrip('/'))), exist_ok=True)
        with open(os.path.join(ROOT, path.lstrip('/')), 'wb') as f:
            f.write(data)
        pack.build()  # keep the double-click copy in step with the new characters
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'saved')

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
print(f'BREACHLINE on http://localhost:{port}/index.html')
http.server.ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
