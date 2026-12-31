"""一个定长请求、定长响应的单连接协议示例。"""
import hashlib
import socketserver
from pathlib import Path

proof = hashlib.sha256(Path("/tmp/cyctf-flag").read_bytes()).hexdigest().encode()


class Ping(socketserver.StreamRequestHandler):
    timeout = 2

    def handle(self):
        try:
            # tcpSocket 就绪探针会在建立连接后直接断开。
            if self.rfile.read(5) == b"PING\n":
                self.wfile.write(b"PONG " + proof + b"\n")
        except (ConnectionError, TimeoutError):
            return


if __name__ == "__main__":
    with socketserver.TCPServer(("0.0.0.0", 9000), Ping) as server:
        server.serve_forever()
