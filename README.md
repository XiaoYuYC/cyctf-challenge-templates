# CYCTF 动态 Flag 题目容器模板

九个独立的 Linux 容器模板，包含三道能直接在浏览器里解答的动态题和六个基础服务示例。每个题目目录都有自己的 `Dockerfile`、`docker-compose.yml` 和入口脚本，能单独构建、启动。容器只接收一个业务变量 `CYCTF_FLAG`。

| 阶段 | 负责的事 |
| --- | --- |
| 本地开发 | 每题的 `docker-compose.yml` 负责构建、透传合成输入和发布本机回环端口。只用于调试可信代码，不限制容器出站或资源用量。 |
| 交付前自检 | 在模板仓库根目录运行 `./.github/scripts/verify.sh`，通过完整沙盒自检后再交付。脚本使用独立的 `docker run` 施加限制。 |
| 正式比赛 | 在 CYCTF 后台配置镜像地址、服务端口、内存档位、实例并发上限和 Flag 规则。平台直接调度镜像并强制执行隔离策略，正式赛不读取题目的 Compose 文件。 |

## 可直接试玩的动态题

| 独立容器 | 玩法 | 后台配置 |
| --- | --- | --- |
| [flag-leet · 星图校准](flag-leet/README.md) | 从八组大小写信号还原字母 | [Leet 基础短语](docs/leet.md) |
| [flag-wordlist · 潮汐航线](flag-wordlist/README.md) | 沿海图坐标寻找五个港口，按顺序拼接港名 | [词表模板与候选词](docs/wordlist.md) |
| [flag-starlark · 信标调度](flag-starlark/README.md) | 按拍号奇偶选择通道，拼接信标读数 | [Starlark 派生脚本](docs/starlark.md) |

准备支持 Linux 容器的 Docker Engine 或 Docker Desktop、Compose v2、Python 3 和 POSIX Shell。进入任一互动题目录运行预览。

```bash
cd flag-leet
./preview.sh
```

脚本使用随机合成输入，自动选择空闲的 `CHALLENGE_PORT`，将本机 `127.0.0.1` 上的该端口映射到容器的 `8080`。在浏览器打开终端显示的 `http://127.0.0.1:<端口>/`，按回车或 Ctrl+C 回收预览。使用远程 Docker 时，回环地址属于 Docker 主机，需将显示的端口转发到本机。

谜面随注入的值变化。容器核对解题步骤的最终答案，答对后才显示该实例的 Flag，选手再将 Flag 原样提交到平台计分。正式出题前请在私有环境中替换公开谜面和解题逻辑。

## 基础服务模板

以下六个示例返回合成输入的 SHA-256 摘要，便于联调。正式出题时请替换摘要应答，勿提交未公开题目、真实答案或部署材料。

| 模板 | 运行时 | 协议与目标端口 | 本地示例 |
| --- | --- | --- | --- |
| [web-nginx](web-nginx/README.md) | Nginx | HTTP · 8080 | 启动时生成静态摘要页，`GET /` 读取 |
| [web-python](web-python/README.md) | Python 标准库 | HTTP · 8080 | `GET /` 返回进程启动时计算的摘要 |
| [web-node](web-node/README.md) | Node.js | HTTP · 8080 | 内置 HTTP 服务，限制连接数与堆大小 |
| [web-php](web-php/README.md) | PHP CLI | HTTP · 8080 | `GET /` 由路由脚本计算摘要 |
| [pwn-tcp](pwn-tcp/README.md) | Python 标准库 | TCP · 9000 | 发送 `PING\n`，收到 `PONG` 和摘要 |
| [crypto-tcp](crypto-tcp/README.md) | Python 标准库 | TCP · 9000 | 连接后读取一行摘要，服务端随即关闭连接 |

## 自定义动态 Flag

`leet`、`wordlist`、`starlark` 三种规则都可搭配任意一个容器模板。平台生成 Flag，容器只接收结果。更换生成规则无需改动镜像或 Compose 文件。脚本派生模式也无需在题目容器中运行 Starlark。

1. 在赛事后台打开「Flag 预演」，按示例填写规则。选择「精确匹配」，将样本数设为 3，点击「实时预演」。
2. 检查三行的格式校验。第 1、2 行对比不同合成单位的同一启动版本，第 1、3 行对比同一单位的两个启动版本。预演不会保存题目，也不会生成正式实例的答案。
3. 在「题库入库」或「本场临时题」选择「动态专属环境」，在「Flag 规范」旁点击「添加此项」，填入已验证的规则。镜像、端口和内存按下方登记流程设置。

公开示例只用于联调。正式题目请私下准备规则材料，勿把预演样本、真实答案或私有词表提交到仓库。

## 本地运行基础服务

本地 Compose 使用 Docker 默认构建架构，交付镜像必须为 `linux/amd64`。首次构建需备好固定摘要的基础镜像，题目运行时无需联网。

以下命令用 Python 3 生成合成输入并从宿主机访问服务。HTTP 默认发布到 `127.0.0.1:8080`，裸 TCP 默认发布到 `127.0.0.1:9000`。若端口已占用，可先执行 `export CHALLENGE_PORT=18080`。该变量只修改本机端口，不影响容器监听端口或后台设置。

```bash
cd web-python
(
  set -eu
  export COMPOSE_PROJECT_NAME="cyctf-demo-$$"
  export CHALLENGE_PORT="${CHALLENGE_PORT:-8080}" CYCTF_FLAG
  CYCTF_FLAG=$(python3 -c 'import secrets; print("CYCTF" + "{" + secrets.token_hex(16) + "}")')
  trap 'docker compose down --rmi local' EXIT
  docker compose config -q
  docker compose up -d --build --wait
  curl --noproxy '*' -fsS "http://127.0.0.1:$CHALLENGE_PORT/"
)
cd ..
```

以上命令输出一行 64 位摘要，退出子 Shell 时回收该项目。**本地仅使用随机合成值**。Docker 管理接口可以查看容器创建时的环境配置。本地调试结束后用 `docker compose down` 销毁容器及其可写层。需要再次注入时请重建容器，入口脚本拒绝覆盖已有输入文件。不要分享完整的容器检查或 Compose 渲染结果。

## 靶机沙盒契约

| 项目 | 约束 |
| --- | --- |
| 启动 | 单容器，镜像内置入口。平台不覆盖命令或参数，不挂载凭据、宿主目录或服务账号令牌 |
| 身份 | UID:GID 固定为 `65532:65532`，丢弃全部 Linux capabilities，禁止提权，兼容 gVisor 的 `runsc` 运行时 |
| 文件 | 只读根文件系统。仅使用 `/tmp` 写入，上限 16 MiB。靶机使用限额临时卷，交付自检用 `tmpfs` 模拟 |
| 资源 | 内存请求与上限同为 256 或 512 MiB，自检按 256 MiB 运行。CPU 请求 50m、上限 500m。临时存储请求 16 MiB、上限 32 MiB |
| 网络 | 禁止出站，服务监听所有容器接口。首个目标端口接受 `tcpSocket` 就绪探测，客户端可在连接后立即断开 |
| 镜像 | 使用审核过的 `linux/amd64` 镜像，正式赛建议用 manifest 摘要固定版本。节点优先复用本地镜像，缺失时按需拉取 |

每题的 `entrypoint.sh` 独立检查唯一业务输入 `CYCTF_FLAG` 的格式。缺失、为空或格式不符时退出。有效输入由 shell 内建命令按原始字节写入 `/tmp/cyctf-flag`，不追加换行，创建权限为 `0400`。随后清除变量并用 `exec` 启动题目服务，最终服务的 `/proc/1/environ` 中不含该变量。不要把输入拼进命令行、日志、文件名或站点目录。

## 自检与出题

完整自检需要 Bash、Python 3.10+、Compose v2 和能够运行 `linux/amd64` 容器的 Docker 环境。在模板仓库根目录执行第一条命令检查全部模板。第二条用于开发中快速检查选中的两个。

```bash
./.github/scripts/verify.sh
./.github/scripts/verify.sh flag-leet flag-starlark
```

[自检脚本](.github/scripts/verify.sh) 先渲染开发 Compose，核对构建目录、输入透传和回环端口。随后独立构建镜像，在禁止出站的内部网桥上按上述沙盒契约运行，限制为 0.5 核、256 MiB 和 64 个进程或线程。脚本扫描源码、镜像元数据和容器文件系统，检查硬编码答案、缺少输入时拒绝启动、两组合成输入的实际应答、受限文件、PID 1 环境及日志。退出时只清理本次创建的容器、镜像标签和网络。

三道互动题的自检会从网页提取线索，分别模拟答错、重试和答对，核对奖励与注入值逐字一致。测试客户端不读取题目源码或答案文件。

1. 在私有出题环境中选取模板并修改服务逻辑。Compose 沿用镜像的运行用户和健康检查。修改监听端口时，同步更新本题 Dockerfile 的 `EXPOSE` 和 `HEALTHCHECK`。新增构建文件时更新 `.dockerignore` 与 `Dockerfile`。
2. 每个题目的构建上下文都是自己的目录。只在本题目录内维护入口、服务文件和编排。依赖随镜像构建，避免在实例启动时下载内容。
3. 更新 [客户端用例](.github/scripts/probe.py) 匹配新协议，继续使用合成输入验证响应。新增目录时同步调整 [自检脚本中的模板列表](.github/scripts/verify.py) 与端口。
4. 上架前在目标靶机验证 gVisor、网络策略、资源限额、实际判题和回收。Docker 本地自检只覆盖容器侧行为。

## 构建镜像并在后台登记

授权登录自己的私有镜像仓库后，从模板仓库根目录执行。将示例仓库地址替换为自己的地址。以下命令会推送所选题目镜像，读取本次构建的 manifest 摘要，并按摘要向仓库确认引用可用。

```bash
(
  set -eu
  template=web-python
  image=registry.example.com/challenges/demo
  meta=$(mktemp)
  trap 'rm -f "$meta"' EXIT
  docker buildx build --platform linux/amd64 --network none \
    --provenance=false --sbom=false --push \
    -t "$image:v1" --metadata-file "$meta" "$template"
  digest=$(python3 - "$meta" <<'PY'
import json, re, sys
with open(sys.argv[1], encoding="utf-8") as f:
    digest = json.load(f)["containerimage.digest"]
if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
    sys.exit("镜像摘要格式不正确")
print(digest)
PY
  )
  docker buildx imagetools inspect "$image@$digest"
  printf 'image = %s@%s\n' "$image" "$digest"
)
```

- **出题人员** 在后台选择「题库入库」或「本场临时题」，选择动态环境，将上面输出的完整镜像地址填入 `image`，再配置资源和 Flag 规则。试解可用 `registry.example.com/challenges/demo:v1`。正式赛建议用 `仓库路径@sha256:摘要` 固定内容，避免不同节点复用同名标签的不同版本。
- **容器端口** 按服务实际监听情况填写 1 至 8 个不重复的目标端口，每个端口选 `http` 或 `tcp`，范围为 1 至 65535。非 root 容器监听 80、443 等低端口时，运行环境须允许非特权端口绑定。不能绑定时可改用 8080 等高端口。
- **靶机运维** Docker 在本地缺少镜像时自动拉取，纯本机 `sha256:` 镜像 ID 仅适用于已缓存的 Docker 镜像。Kubernetes 使用 `IfNotPresent`。私有仓库需确保运行环境可拉取，或在各目标节点预载相同引用。不要把凭据写入镜像地址。
- **试解与换版** 在隔离环境确认启动、访问、提交判题和回收。服务代码变更时重新构建，在后台新题目版本中填写新的镜像地址。仅调整题面或计分规则时无需重建镜像。

## 许可

本仓库的模板和自检脚本采用 [MIT 许可证](LICENSE)，版权所有 © 2026 hujiayucc。基础镜像与第三方软件遵循各自的许可条款。
