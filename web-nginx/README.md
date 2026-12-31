# Nginx 静态 HTTP

[启动脚本](entrypoint.sh) 在进程启动前计算一次摘要，只把摘要写入 `/tmp/site/proof.txt`。[Nginx 配置](nginx.conf) 的站点根目录是 `/tmp/site`，不包含受限输入文件。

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

适合不需要应用服务器的静态交互。新增页面时只把允许公开的文件放到站点目录，保留 `/tmp` 下的 PID 和缓存路径。

在完整模板仓库中可从本目录执行 `../.github/scripts/verify.sh web-nginx` 验证原始示例。修改响应协议后同步更新相应测试。通过[镜像构建与登记流程](https://github.com/XiaoYuYC/cyctf-challenge-templates#构建镜像并在后台登记)取得摘要，再到后台填写题目资料、`http` 协议、目标端口 `8080`、内存档位和 Flag 规则。
