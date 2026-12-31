"""从同一内部网桥上的独立客户端发起就绪探测和示例请求。"""
import http.client
import socket
import sys
import time


def wait_ready(address):
    deadline = time.monotonic() + 15
    while True:
        try:
            with socket.create_connection(address, timeout=1):
                return
        except OSError:
            if time.monotonic() >= deadline:
                sys.exit("tcpSocket 就绪超时")
            time.sleep(0.2)


def request(name, address):
    if name.startswith("web-"):
        conn = http.client.HTTPConnection(*address, timeout=4)
        try:
            conn.request("GET", "/")
            response = conn.getresponse()
            if response.status != 200:
                sys.exit(f"HTTP 状态异常 {response.status}")
            return response.read(128)
        finally:
            conn.close()
    with socket.create_connection(address, timeout=4) as sock:
        if name == "pwn-tcp":
            sock.sendall(b"PING\n")
        with sock.makefile("rb") as stream:
            return stream.read(128)


name, host, port, digest = sys.argv[1:]
address = (host, int(port))
wait_ready(address)
expected = (b"PONG " if name == "pwn-tcp" else b"") + digest.encode("ascii") + b"\n"
if request(name, address) != expected:
    sys.exit("响应与本次合成输入的摘要不匹配")
