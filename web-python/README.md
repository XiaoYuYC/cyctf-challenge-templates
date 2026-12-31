# Python HTTP

[server.py](server.py) 使用标准库 `HTTPServer`，启动时读取一次受限文件，在内存中保留响应摘要。不会下载依赖或写入字节码缓存。

服务监听 `8080`。请求 `GET /` 会返回一行小写十六进制 SHA-256 摘要。只用合成输入进行联调，正式出题前请替换演示应答。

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
  docker compose exec -T challenge busybox wget -qO- http://127.0.0.1:8080/
)
```

## 修改与自检

可以在 `Handler.do_GET` 中替换演示路由。示例按顺序处理请求，保留超时限制，避免空闲连接长期占用服务。

在完整模板仓库中可从本目录执行 `../.github/scripts/verify.sh web-python` 验证原始示例。修改响应协议后同步更新相应测试。通过[镜像构建与登记流程](https://github.com/XiaoYuYC/cyctf-challenge-templates#构建镜像并在后台登记)取得摘要，再到后台填写题目资料、`http` 协议、目标端口 `8080`、内存档位和 Flag 规则。
