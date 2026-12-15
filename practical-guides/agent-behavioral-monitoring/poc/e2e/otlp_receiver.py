"""Minimal OTLP/HTTP JSON receiver: appends every POST body to <outdir>/<signal>.jsonl."""
import gzip, json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.headers.get("Content-Encoding") == "gzip":
            body = gzip.decompress(body)
        signal = self.path.rstrip("/").split("/")[-1] or "unknown"
        ctype = self.headers.get("Content-Type", "")
        with open(OUT / f"{signal}.jsonl", "a") as f:
            if "json" in ctype:
                f.write(json.dumps(json.loads(body)) + "\n")
            else:
                f.write(json.dumps({"_non_json_content_type": ctype, "_bytes": len(body)}) + "\n")
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(b"{}")
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", int(sys.argv[2])), H).serve_forever()
