"""连接后返回单行摘要，无需客户端输入。"""
import hashlib
import socket
from pathlib import Path

proof = hashlib.sha256(Path("/tmp/cyctf-flag").read_bytes()).hexdigest().encode()


def serve():
    with socket.create_server(("0.0.0.0", 9000)) as listener:
        while True:
            client, _ = listener.accept()
            with client:
                client.settimeout(2)
                try:
                    client.sendall(proof + b"\n")
                except (ConnectionError, TimeoutError):
                    # 允许就绪探针只连通端口，不读取内容。
                    continue


if __name__ == "__main__":
    serve()
