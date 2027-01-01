# 单行应答 TCP

[server.py](server.py) 在启动时计算受限文件的 SHA-256 摘要。连接建立后发送一行小写十六进制摘要并关闭，不读取客户端输入。

服务监听 `9000`，使用裸 TCP，响应以换行结束。只用合成输入进行联调，正式出题前请替换演示应答。

## 在本目录运行

本目录可以独立构建。[docker-compose.yml](docker-compose.yml) 只用于本地开发调试，使用本题的 [Dockerfile](Dockerfile) 和[入口脚本](entrypoint.sh)。默认发布到 `127.0.0.1:9000`，可用 `CHALLENGE_PORT` 更改宿主机端口。以下命令需要 Compose v2、Python 3 和 `nc`，只使用临时合成输入。

```bash
(
  set -eu
  export COMPOSE_PROJECT_NAME="cyctf-demo-$$"
  export CHALLENGE_PORT="${CHALLENGE_PORT:-9000}" CYCTF_FLAG
  CYCTF_FLAG=$(python3 -c 'import secrets; print("CYCTF" + "{" + secrets.token_hex(16) + "}")')
  trap 'docker compose down --rmi local' EXIT
  docker compose up -d --build --wait
  nc -w 3 127.0.0.1 "$CHALLENGE_PORT" </dev/null
)
```

## 修改与自检

适合演示连接即返回数据的文本协议。在 `serve` 中替换应答内容，保留写入超时并允许就绪探针提前断开。

交付前须在模板仓库根目录运行 `./.github/scripts/verify.sh` 并通过完整沙盒自检。开发时可在本目录运行 `../.github/scripts/verify.sh crypto-tcp` 单独检查本题。修改响应协议后同步更新测试。

正式赛不读取 Compose。按[镜像登记流程](https://github.com/XiaoYuYC/cyctf-challenge-templates#构建镜像并在后台登记)取得完整镜像地址后，在 CYCTF 后台配置 `image`、`tcp` 协议、目标端口 `9000`、内存档位、实例并发上限和 Flag 规则。平台调度镜像并强制执行安全隔离。
