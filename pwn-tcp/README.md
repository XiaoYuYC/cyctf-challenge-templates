# 定长交互 TCP

[server.py](server.py) 用 Python 标准库实现有界请求。每个连接只读 5 字节，最多等待 2 秒，收到 `PING` 加换行才返回 `PONG`、一个空格和摘要。

服务监听 `9000`，使用裸 TCP，响应以换行结束。只用合成输入进行联调，正式出题前请替换演示应答。

## 在本目录运行

本目录可以单独复制、改名和构建。[Compose](docker-compose.yml) 仅使用当前目录的 [Dockerfile](Dockerfile) 和[入口脚本](entrypoint.sh)。服务仅接入内部网络，以下命令在容器内请求本机端口。

```bash
(
  set -eu
  export COMPOSE_PROJECT_NAME="cyctf-demo-$$"
  export CYCTF_FLAG
  CYCTF_FLAG=$(python3 -c 'import secrets; print("CYCTF" + "{" + secrets.token_hex(16) + "}")')
  trap 'docker compose down --rmi local' EXIT
  docker compose up -d --build --wait
  printf 'PING\n' | docker compose exec -T challenge busybox nc -n -w 3 127.0.0.1 9000
)
```

## 修改与自检

在 `Ping.handle` 中替换请求处理逻辑。就绪探针会只连接后断开，不能依赖每个连接都发来完整请求。示例不执行客户端命令。

在完整模板仓库中可从本目录执行 `../.github/scripts/verify.sh pwn-tcp` 验证原始示例。修改响应协议后同步更新相应测试。通过[镜像构建与登记流程](https://github.com/XiaoYuYC/cyctf-challenge-templates#构建镜像并在后台登记)取得摘要，再到后台填写题目资料、`tcp` 协议、目标端口 `9000`、内存档位和 Flag 规则。
