# PHP HTTP

[router.php](router.php) 用 PHP 内置 HTTP 服务器处理请求，仅接受根路径的 GET。使用 `hash_file` 计算受限文件的摘要，不把该文件放进站点目录。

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

替换路由逻辑时保持固定文件路径。启动参数将 PHP 内存上限设为 64 MiB，关闭错误详情回显。该服务只适合隔离演练。

在完整模板仓库中可从本目录执行 `../.github/scripts/verify.sh web-php` 验证原始示例。修改响应协议后同步更新相应测试。通过[镜像构建与登记流程](https://github.com/XiaoYuYC/cyctf-challenge-templates#构建镜像并在后台登记)取得摘要，再到后台填写题目资料、`http` 协议、目标端口 `8080`、内存档位和 Flag 规则。
