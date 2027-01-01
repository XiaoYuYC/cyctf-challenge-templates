# PHP HTTP

[router.php](router.php) 用 PHP 内置 HTTP 服务器处理请求，仅接受根路径的 GET。使用 `hash_file` 计算受限文件的摘要，不把该文件放进站点目录。

服务监听 `8080`。请求 `GET /` 会返回一行小写十六进制 SHA-256 摘要。只用合成输入进行联调，正式出题前请替换演示应答。

## 在本目录运行

本目录可以独立构建。[docker-compose.yml](docker-compose.yml) 只用于本地开发调试，使用本题的 [Dockerfile](Dockerfile) 和[入口脚本](entrypoint.sh)。默认发布到 `127.0.0.1:8080`，可用 `CHALLENGE_PORT` 更改宿主机端口。以下命令需要 Compose v2、Python 3 和 `curl`，只使用临时合成输入。

```bash
(
  set -eu
  export COMPOSE_PROJECT_NAME="cyctf-demo-$$"
  export CHALLENGE_PORT="${CHALLENGE_PORT:-8080}" CYCTF_FLAG
  CYCTF_FLAG=$(python3 -c 'import secrets; print("CYCTF" + "{" + secrets.token_hex(16) + "}")')
  trap 'docker compose down --rmi local' EXIT
  docker compose up -d --build --wait
  curl --noproxy '*' -fsS "http://127.0.0.1:$CHALLENGE_PORT/"
)
```

## 修改与自检

替换路由逻辑时保持固定文件路径。启动参数将 PHP 内存上限设为 64 MiB，关闭错误详情回显。该服务只适合隔离演练。

交付前须在模板仓库根目录运行 `./.github/scripts/verify.sh` 并通过完整沙盒自检。开发时可在本目录运行 `../.github/scripts/verify.sh web-php` 单独检查本题。修改响应协议后同步更新测试。

正式赛不读取 Compose。按[镜像登记流程](https://github.com/XiaoYuYC/cyctf-challenge-templates#构建镜像并在后台登记)取得完整镜像地址后，在 CYCTF 后台配置 `image`、`http` 协议、目标端口 `8080`、内存档位、实例并发上限和 Flag 规则。平台调度镜像并强制执行安全隔离。
