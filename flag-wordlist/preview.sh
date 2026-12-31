#!/bin/sh
# 仅供原生 Linux Docker 本地预览，不打入镜像。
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
    CYCTF_FLAG="$sample" docker compose --env-file /dev/null -f docker-compose.yml -p "$project" "$@"
}
cleanup() {
    compose down --timeout 2 --rmi local
}
trap cleanup EXIT
trap 'exit 130' INT TERM HUP

compose up --build -d --wait --wait-timeout 30
host=$(docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$(compose ps -q challenge)")
test -n "$host"
printf '请在本机浏览器打开 http://%s:8080/\n按回车结束预览并清理。\n' "$host"
read -r finish || :
