#!/usr/bin/env bash
# 在独立的内部网桥上验证选中的模板。无参数时检查全部模板。
set +x
set -euo pipefail
unset CYCTF_FLAG
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
cd -- "$script_dir/../.."

for cmd in docker python3; do
    command -v "$cmd" >/dev/null || { echo "需要 $cmd" >&2; exit 1; }
done
docker info >/dev/null
run="cyctf-verify-$(python3 -IB -c 'import secrets; print(secrets.token_hex(12))')"
label="cyctf.verify=$run"

# 只回收本次随机标识下的容器、镜像标签和网络，保留共用基础镜像。
cleanup() {
    local rc=$? ids tags networks
    trap - EXIT INT TERM HUP
    set +e
    ids=$(docker container ls -aq --filter "label=$label") || rc=1
    for id in $ids; do
        docker container rm -f "$id" >/dev/null || rc=1
    done
    tags=$(docker image ls --filter "reference=$run:*" --format '{{.Repository}}:{{.Tag}}') || rc=1
    for tag in $tags; do
        docker image rm "$tag" >/dev/null || rc=1
    done
    networks=$(docker network ls -q --filter "label=$label") || rc=1
    for network in $networks; do
        docker network rm "$network" >/dev/null || rc=1
    done
    exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

docker network create --driver bridge --internal --label "$label" "$run" >/dev/null
python3 -IB "$script_dir/verify.py" "$run" "$@"
