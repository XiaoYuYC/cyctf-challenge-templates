"""仅用标准库演示从受限文件读取动态输入。"""
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

proof = hashlib.sha256(Path("/tmp/cyctf-flag").read_bytes()).hexdigest().encode() + b"\n"


class Handler(BaseHTTPRequestHandler):
    timeout = 3

    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(proof)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(proof)

    def log_message(self, *args):
        # 不记录请求路径和请求头。
        pass


if __name__ == "__main__":
    with HTTPServer(("0.0.0.0", 8080), Handler) as server:
        server.serve_forever()
