#!/bin/sh
# 仅供本机预览，不打入镜像。
set +x
set -eu
cd "$(dirname "$0")"
unset CYCTF_FLAG
project="cyctf-flag-wordlist-$(python3 -IB -c 'import secrets; print(secrets.token_hex(8))')"
sample=$(python3 -IB - <<'PY'
import secrets
words = ("ivy", "gale", "reed", "wave", "dove", "sand", "rain", "pine")
body = "_".join("-".join(secrets.choice(words) for _ in range(3)) for _ in range(2))
print("CYCTF" + "{" + body + "}")
PY
)

compose() {
    CYCTF_FLAG="$sample" CHALLENGE_PORT="$port" docker compose --env-file /dev/null -f docker-compose.yml -p "$project" "$@"
}
cleanup() {
    compose down --timeout 2 --rmi local
}
port=8080
trap cleanup EXIT
trap 'exit 130' INT TERM HUP

compose build
# 构建完成后再选端口，缩短释放本机套接字到 Docker 绑定之间的间隔。
port=$(python3 -IB - <<'PY'
import socket
with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    print(sock.getsockname()[1])
PY
)
compose up -d --no-build --wait --wait-timeout 30
if [ "$(compose port challenge 8080)" != "127.0.0.1:$port" ]; then
    echo '预览端口映射与预期不符' >&2
    exit 1
fi
printf '请在本机浏览器打开 http://127.0.0.1:%s/\n按回车结束预览并清理。\n' "$port"
read -r finish || :
