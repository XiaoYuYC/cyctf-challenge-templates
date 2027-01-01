# Node.js HTTP

[server.mjs](server.mjs) 只使用 Node.js 内置模块，启动时计算一次摘要。入口将 V8 老生代内存上限设为 96 MiB，为进程和运行时留出空间。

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

在 `createServer` 回调中编写交互。依赖应在构建时准备，启动时不要执行包安装、访问外部接口或记录请求中的敏感内容。

交付前须在模板仓库根目录运行 `./.github/scripts/verify.sh` 并通过完整沙盒自检。开发时可在本目录运行 `../.github/scripts/verify.sh web-node` 单独检查本题。修改响应协议后同步更新测试。

正式赛不读取 Compose。按[镜像登记流程](https://github.com/XiaoYuYC/cyctf-challenge-templates#构建镜像并在后台登记)取得完整镜像地址后，在 CYCTF 后台配置 `image`、`http` 协议、目标端口 `8080`、内存档位、实例并发上限和 Flag 规则。平台调度镜像并强制执行安全隔离。
