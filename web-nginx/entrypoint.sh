#!/bin/sh
set -eu
export LC_ALL=C

reject() {
    echo 'CYCTF_FLAG is missing or invalid' >&2
    exit 64
}

# 只接受平台外壳和 1 至 100 个可打印、无空白和花括号的 ASCII 字符。
case "${CYCTF_FLAG-}" in
    CYCTF\{?*\}) ;;
    *) reject ;;
esac
body=${CYCTF_FLAG#*\{}
body=${body%\}}
case "$body" in
    *[![:graph:]]*|*'{'*|*'}'*) reject ;;
esac
[ "${#body}" -le 100 ] || reject

# 用 shell 内建命令一次创建 0400 文件，拒绝覆盖已有文件。
set -C
umask 0377
printf '%s' "$CYCTF_FLAG" > /tmp/cyctf-flag
unset CYCTF_FLAG body
umask 0077

# 用 exec 替换初始进程，服务的 /proc/1/environ 中不再保留注入值。
proof=$(sha256sum < /tmp/cyctf-flag)
mkdir -m 0700 /tmp/site
printf '%s\n' "${proof%% *}" > /tmp/site/proof.txt
exec nginx -c /app/nginx.conf -g 'daemon off;'
