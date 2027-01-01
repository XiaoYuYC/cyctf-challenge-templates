# Python HTTP

[server.py](server.py) 使用标准库 `HTTPServer`，启动时读取一次受限文件，在内存中保留响应摘要。不会下载依赖或写入字节码缓存。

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

可以在 `Handler.do_GET` 中替换演示路由。示例按顺序处理请求，保留超时限制，避免空闲连接长期占用服务。

交付前须在模板仓库根目录运行 `./.github/scripts/verify.sh` 并通过完整沙盒自检。开发时可在本目录运行 `../.github/scripts/verify.sh web-python` 单独检查本题。修改响应协议后同步更新测试。

正式赛不读取 Compose。按[镜像登记流程](https://github.com/XiaoYuYC/cyctf-challenge-templates#构建镜像并在后台登记)取得完整镜像地址后，在 CYCTF 后台配置 `image`、`http` 协议、目标端口 `8080`、内存档位、实例并发上限和 Flag 规则。平台调度镜像并强制执行安全隔离。
