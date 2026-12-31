"""从同一内部网桥上的独立客户端发起就绪探测和示例请求。"""
import hashlib
import html
import http.client
import re
import socket
import sys
import time
from urllib.parse import urlencode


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


def puzzle_request(address, path, answer=None):
    conn = http.client.HTTPConnection(*address, timeout=4)
    try:
        if answer is None:
            conn.request("GET", path)
        else:
            conn.request("POST", path, urlencode({"answer": answer}),
                         {"Content-Type": "application/x-www-form-urlencoded"})
        response = conn.getresponse()
        if response.status != 200 or response.getheader("Cache-Control") != "no-store":
            sys.exit("题面请求状态或缓存策略不正确")
        return response.read(32768).decode()
    finally:
        conn.close()


def solve(name, page):
    # 像参赛者一样只读取 HTTP 页面，不访问容器文件、环境或题目实现。
    if name == "flag-leet":
        signals = re.findall(r"<small>\d{2}</small><b>([A-Za-z]{5})</b>", page)
        if len(signals) != 8:
            sys.exit("星图信号不完整")
        return "".join(chr(64 + int("".join("1" if c.isupper() else "0" for c in word), 2))
                       for word in signals)
    if name == "flag-wordlist":
        ports = re.findall(r"<small>([A-D][1-4])</small><b>([A-Z]+)</b><span>→ (\w+)</span>", page)
        chart = {pos: (word, target) for pos, word, target in ports}
        start = re.search(r'<strong id="start">([A-D][1-4])</strong>', page)
        if len(chart) != 16 or not start:
            sys.exit("航线图不完整")
        pos, route = start[1], []
        for _ in range(5):
            word, pos = chart[pos]
            route.append(word)
        if pos != "END" or len(set(route)) != 5:
            sys.exit("航线未在五站后结束")
        return "-".join(route)
    if name == "flag-starlark":
        rows = re.findall(r'<th scope="row">(\d+)</th><td>(\w{2})</td><td>(\w{2})</td>', page)
        if len(rows) != 6 or {int(row[0]) % 2 for row in rows} != {0, 1}:
            sys.exit("信标读数不完整")
        return "".join((left, right)[int(tick) % 2] for tick, left, right in rows)
    sys.exit("未知题目类型")


def play(name, address, digest):
    page = puzzle_request(address, "/")
    css = puzzle_request(address, "/style.css")
    wrong = puzzle_request(address, "/solve", "wrong")
    if any("CYCTF" + "{" in html.unescape(part) or 'id="reward"' in part
           for part in (page, css, wrong)):
        sys.exit("题面、样式或错误响应泄露答案")
    if 'role="alert"' not in wrong or 'name="answer"' not in page or not css:
        sys.exit("缺少表单、样式或答错提示")
    answer = solve(name, page)
    if answer != solve(name, wrong):
        sys.exit("重试时题面变化")
    result = puzzle_request(address, "/solve", answer.lower())
    rewards = re.findall(r'<code id="reward">([^<]+)</code>', result)
    if len(rewards) != 1 or hashlib.sha256(html.unescape(rewards[0]).encode()).hexdigest() != digest:
        sys.exit("解答成功后返回值与注入值不一致")
    if puzzle_request(address, "/") != page:
        sys.exit("通关后重新访问题面出现残留")
    # 仅返回初始题面的指纹，供自检比较两个实例，不输出解答或奖励。
    return hashlib.sha256(page.encode()).hexdigest()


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
if name.startswith("flag-"):
    print(play(name, address, digest))
    sys.exit(0)
expected = (b"PONG " if name == "pwn-tcp" else b"") + digest.encode("ascii") + b"\n"
if request(name, address) != expected:
    sys.exit("响应与本次合成输入的摘要不匹配")
