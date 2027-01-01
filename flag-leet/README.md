# 星图校准 · `leet`

把每组英文信号中大写字母对应的权重相加，再按 A 至 Z 的顺序换成字母。八组信号给出八个字母。答案由服务端核对，答错可以重试，答对后页面显示该实例的 Flag，选手再回到平台提交。

## 一条命令预览

准备支持 Linux 容器的 Docker Engine 或 Docker Desktop、Compose v2、Python 3 和 POSIX Shell。进入本目录运行。

```bash
./preview.sh
```

[预览脚本](preview.sh) 会生成临时合成输入、构建镜像并显示浏览器地址。本地样本随机改变短语的大小写。按回车或 Ctrl+C 清理本次预览。脚本自动选择空闲的 `CHALLENGE_PORT`，请打开终端显示的 `http://127.0.0.1:<端口>/`。远程开发时，将 Docker 主机上的该端口转发到本机。

## 作为独立题目使用

1. 保留本目录全部文件（包括 `.dockerignore`）。[Compose](docker-compose.yml) 和 [Dockerfile](Dockerfile) 的构建上下文均为本目录，无需其他模板或仓库根目录文件。
2. 在 [server.py](server.py) 中更换谜面逻辑，在 [index.html](index.html) 和 [style.css](style.css) 中调整题面。`make_puzzle()` 为每个字母分配一个 1 到 26 的数字，再用五个位置的大小写表示这个数字。更换 `labels` 时，每个词保留五个小写英文字母。若增减组数，同步修改页面说明和输入长度。
3. 按[镜像登记流程](https://github.com/XiaoYuYC/cyctf-challenge-templates#构建镜像并在后台登记)构建并推送镜像。后台选择动态专属环境，配置 HTTP、目标端口 `8080`、内存档位、实例并发上限和完整镜像地址 `image`。选择 `leet`，填写基础短语并开启区分大小写。参见[后台配置示例](https://github.com/XiaoYuYC/cyctf-challenge-templates/blob/main/docs/leet.md)。
4. [入口脚本](entrypoint.sh) 只接收平台注入的 `CYCTF_FLAG`。服务按该值布置谜面，`GET /` 不返回 Flag，`POST /solve` 仅在解答正确时返回原值。表单解答不区分字母大小写，提交到平台的 Flag 请原样复制。

本题的 `docker-compose.yml` 仅用于本地开发调试，手动运行时默认发布到 `127.0.0.1:8080`。正式赛不读取 Compose。CYCTF 按后台设置调度镜像并强制执行安全隔离。

公开示例适合练习和联调。正式出题请在私有环境中替换谜面和解题逻辑，不要提交真实答案。

## 自动自检

交付前须在模板仓库根目录运行 `./.github/scripts/verify.sh` 并通过完整沙盒自检。开发时可在本目录单独检查本题，客户端会根据页面线索解题并核对答错重试、奖励和运行限制。

```bash
../.github/scripts/verify.sh flag-leet
```
