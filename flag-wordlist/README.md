# 潮汐航线 · `wordlist`

从高亮港口出发，按格子中的目的地坐标移动到 END。按顺序收集五个港名，包含起点和终点，用短横线连接。答案由服务端核对，答错可以重试，答对后页面显示该实例的 Flag，选手再回到平台提交。

## 一条命令预览

在安装了 Docker Engine、Compose v2 和 Python 3 的原生 Linux 主机上，进入本目录运行。

```bash
./preview.sh
```

[预览脚本](preview.sh) 会生成临时合成输入、构建镜像并显示浏览器地址。本地样本把两段随机词组用下划线连接。按回车或 Ctrl+C 清理本次预览。地址使用 Docker 内部网桥，未发布宿主机端口，需要在能直接访问该网桥的本机打开。使用远程 Docker 或 Docker Desktop 时，可改用下方自动自检。

## 作为独立题目使用

1. 保留本目录全部文件（包括 `.dockerignore`）。[Compose](docker-compose.yml) 和 [Dockerfile](Dockerfile) 的构建上下文均为本目录，无需其他模板或仓库根目录文件。
2. 在 [server.py](server.py) 中更换谜面逻辑，在 [index.html](index.html) 和 [style.css](style.css) 中调整题面。`make_puzzle()` 打乱 16 个港名和航线顺序，从倒数第五站开局。更换 `words` 时保留 16 个不重复的英文港名。若更改航程或词长，同步修改页面说明和输入长度。港名只用来解题，后台派发 Flag 的词表单独配置。
3. 按[镜像登记流程](https://github.com/XiaoYuYC/cyctf-challenge-templates#构建镜像并在后台登记)构建并预载镜像。后台选择动态专属环境，配置 HTTP、目标端口 `8080`、内存 `256 MiB` 和镜像摘要。选择 `wordlist`，先填写词表模板，再同步槽位、填写候选词。参见[后台配置示例](https://github.com/XiaoYuYC/cyctf-challenge-templates/blob/main/docs/wordlist.md)。
4. [入口脚本](entrypoint.sh) 只接收平台注入的 `CYCTF_FLAG`。服务按该值布置谜面，`GET /` 不返回 Flag，`POST /solve` 仅在解答正确时返回原值。表单解答不区分字母大小写，提交到平台的 Flag 请原样复制。

公开示例适合练习和联调。正式出题请在私有环境中替换谜面和解题逻辑，不要提交真实答案。

## 自动自检

在完整模板仓库中，从本目录执行以下命令。客户端根据页面线索独立解题，检查答错重试、答对结果、两组动态输入及容器约束。

```bash
../.github/scripts/verify.sh flag-wordlist
```
