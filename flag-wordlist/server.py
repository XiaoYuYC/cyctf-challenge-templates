"""潮汐航线。每个港口只指向下一站，沿航线收集五个词。"""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from random import Random
from string import Template
from urllib.parse import parse_qs


def make_puzzle(rng):
    words = ["BAY", "CAPE", "REEF", "LAKE", "PORT", "ISLE", "JADE", "MIST",
             "WAVE", "TIDE", "ROCK", "DUNE", "SAND", "COVE", "PINE", "GULL"]
    positions = [f"{col}{row}" for row in range(1, 5) for col in "ABCD"]
    rng.shuffle(words)
    ports = dict(zip(positions, words))
    # 随机排列后串成单向航线，从倒数第五站开始，保证必达且不绕圈。
    route = rng.sample(positions, len(positions))
    links = dict(zip(route, route[1:] + ["END"]))
    start = route[-5]
    answer = "-".join(ports[pos] for pos in route[-5:])
    cells = []
    for pos in positions:
        mark = ' class="start"' if pos == start else ""
        cells.append(f'<li{mark}><small>{pos}</small><b>{ports[pos]}</b>'
                     f'<span>→ {links[pos]}</span></li>')
    return answer, {"start": start, "board": "".join(cells)}


BASE = Path(__file__).resolve().parent
PAGE = Template((BASE / "index.html").read_text(encoding="utf-8"))
STYLE = (BASE / "style.css").read_bytes()


class Handler(BaseHTTPRequestHandler):
    timeout = 4

    def reply(self, status, data=b"", kind="text/html"):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'self'; "
                         "form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)

    def show(self, feedback=""):
        self.reply(200, PAGE.substitute(**self.server.clues, feedback=feedback).encode())

    def do_GET(self):
        if self.path == "/":
            self.show()
        elif self.path == "/style.css":
            self.reply(200, STYLE, "text/css")
        elif self.path == "/favicon.ico":
            self.reply(204)
        else:
            self.reply(404)

    def do_POST(self):
        if self.path != "/solve":
            return self.reply(404)
        if self.headers.get_content_type() != "application/x-www-form-urlencoded":
            return self.reply(415)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 256:
                return self.reply(400)
            body = self.rfile.read(size)
            if len(body) != size:
                return self.reply(400)
            form = parse_qs(body.decode("ascii"), strict_parsing=True, max_num_fields=1,
                            keep_blank_values=True, errors="strict")
            answer = form["answer"][0].strip()
        except (KeyError, ValueError):
            return self.reply(400)

        if answer.isascii() and answer.upper() == self.server.solution:
            self.show('<div role="status">解答正确，将下方 Flag 提交到平台。'
                      f'<code id="reward">{escape(self.server.reward)}</code></div>')
        else:
            self.show('<div role="alert">解答不匹配，请核对顺序和格式后再试。</div>')

    def log_message(self, *args):
        # 不记录请求、提交内容或返回值。
        pass


if __name__ == "__main__":
    value = Path("/tmp/cyctf-flag").read_text(encoding="ascii")
    with HTTPServer(("0.0.0.0", 8080), Handler) as server:
        # 随机数仅用于编排谜面。Flag 始终由平台生成，原样作为通关奖励。
        server.reward = value
        server.solution, server.clues = make_puzzle(Random("flag-wordlist-v1:" + value))
        server.serve_forever()
