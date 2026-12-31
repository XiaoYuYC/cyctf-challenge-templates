# CYCTF 动态 Flag 题目容器模板

六个独立的 Linux 容器示例，用于在本地验证动态输入、网络服务和资源限制。每个题目目录都有自己的 `Dockerfile` 和 `docker-compose.yml`，可以单独启动。**题目信息在 CYCTF 后台维护**，镜像只提供服务，运行时由平台注入一个 `CYCTF_FLAG`。

示例返回合成输入的 SHA-256 摘要，方便确认同一镜像能随实例改变响应。正式出题前请替换演示逻辑，移除示例摘要接口，勿将未公开题目、真实答案或部署材料提交到本仓库。

## 选择模板

| 模板 | 运行时 | 协议与目标端口 | 本地示例 |
| --- | --- | --- | --- |
| [web-nginx](web-nginx/README.md) | Nginx | HTTP · 8080 | 启动时生成静态摘要页，`GET /` 读取 |
| [web-python](web-python/README.md) | Python 标准库 | HTTP · 8080 | `GET /` 返回进程启动时计算的摘要 |
| [web-node](web-node/README.md) | Node.js | HTTP · 8080 | 内置 HTTP 服务，限制连接数与堆大小 |
| [web-php](web-php/README.md) | PHP CLI | HTTP · 8080 | `GET /` 由路由脚本计算摘要 |
| [pwn-tcp](pwn-tcp/README.md) | Python 标准库 | TCP · 9000 | 发送 `PING\n`，收到 `PONG` 和摘要 |
| [crypto-tcp](crypto-tcp/README.md) | Python 标准库 | TCP · 9000 | 连接后读取一行摘要，服务端随即关闭连接 |

## 自定义动态 Flag

下面三种规则可以搭配任意一个容器模板。规则由平台执行，容器始终从 `CYCTF_FLAG` 接收结果。更换生成规则无需改动镜像或 Compose 文件。

| 想要的效果 | 后台模式 | 可直接粘贴的示例 |
| --- | --- | --- |
| 保留短语和分隔符，只改变字母大小写 | `leet` | [星图短语](docs/leet.md) |
| 用几组词拼成便于辨认的短句 | `wordlist` | [双段地名，含三组完整词表](docs/wordlist.md) |
| 自定标记和派生逻辑，按参赛单位与启动版本生成 | `starlark` | [信标编号，含完整脚本](docs/starlark.md) |

1. 在赛事后台打开「Flag 预演」，按示例填写规则。选择「精确匹配」，将样本数设为 3，点击「实时预演」。
2. 检查三行的格式校验。第 1、2 行对比不同合成单位的同一启动版本，第 1、3 行对比同一单位的两个启动版本。预演不会保存题目，也不会生成正式实例的答案。
3. 在「题库入库」或「本场临时题」选择「动态专属环境」，在「Flag 规范」旁点击「添加此项」，填入已验证的规则。镜像、端口和内存按下方登记流程设置。

公开示例只用于联调。正式题目请私下准备规则材料，勿把预演样本、真实答案或私有词表提交到仓库。

## 本地运行

需要 Linux、Docker Engine、Compose v2、Bash 和 Python 3.10+。构建目标为 `linux/amd64`。首次构建需要能拉取固定摘要的基础镜像，题目运行时无需联网。

以下命令只启动 Python HTTP 示例。进入其他题目目录即可使用该题自己的编排和测试命令。每个题目目录都可单独复制、改名，并在目录内运行 `docker build --platform linux/amd64 .` 或 `docker compose up --build`。复制时请同时保留隐藏文件 `.dockerignore`。

```bash
cd web-python
(
  set -eu
  export COMPOSE_PROJECT_NAME="cyctf-demo-$$"
  export CYCTF_FLAG
  CYCTF_FLAG=$(python3 -c 'import secrets; print("CYCTF" + "{" + secrets.token_hex(16) + "}")')
  trap 'docker compose down --rmi local' EXIT
  docker compose config -q
  docker compose up -d --build --wait
  docker compose exec -T challenge busybox wget -qO- http://127.0.0.1:8080/
)
cd ..
```

每份编排只有一个 `challenge` 服务和独立的内部网桥，不发布宿主机端口。以上命令输出一行 64 位摘要，退出子 shell 时回收该项目。**本地仅使用随机合成值**。即使 PID 1 的环境已清理，Docker 管理接口仍可查看创建容器时的环境配置。不要在本地使用赛事答案，也不要分享完整的容器检查或 Compose 渲染结果。

## 靶机沙盒契约

| 项目 | 约束 |
| --- | --- |
| 启动 | 单容器，镜像内置入口。平台不覆盖命令或参数，不挂载凭据、宿主目录或服务账号令牌 |
| 身份 | UID:GID 固定为 `65532:65532`，丢弃全部 Linux capabilities，禁止提权，兼容 gVisor 的 `runsc` 运行时 |
| 文件 | 只读根文件系统。仅使用 `/tmp` 写入，上限 16 MiB。靶机使用限额临时卷，本地用 `tmpfs` 模拟 |
| 资源 | 内存请求与上限同为 256 或 512 MiB，示例按 256 MiB 运行。CPU 请求 50m、上限 500m。临时存储请求 16 MiB、上限 32 MiB |
| 网络 | 禁止出站，服务监听所有容器接口。首个目标端口接受 `tcpSocket` 就绪探测，客户端可在连接后立即断开 |
| 镜像 | 使用审核过的 `linux/amd64` 镜像，按 manifest 摘要固定。目标节点必须预先缓存镜像，实例启动时不拉取 |

每题的 `entrypoint.sh` 独立检查唯一业务输入 `CYCTF_FLAG` 的格式。缺失、为空或格式不符时退出。有效输入由 shell 内建命令按原始字节写入 `/tmp/cyctf-flag`，不追加换行，创建权限为 `0400`。随后清除变量并用 `exec` 启动题目服务，最终服务的 `/proc/1/environ` 中不含该变量。不要把输入拼进命令行、日志、文件名或站点目录。

## 自检与出题

在模板仓库根目录运行以下命令。第一条检查全部模板，第二条只检查选中的两个。

```bash
./.github/scripts/verify.sh
./.github/scripts/verify.sh web-python pwn-tcp
```

[自检脚本](.github/scripts/verify.sh) 核对独立编排、镜像用户、架构与端口，扫描源码、镜像元数据和未注入输入的容器文件系统，检查是否存在硬编码答案。它先验证缺少动态输入时拒绝启动，再向同一镜像的两个新实例注入不同的合成值。独立客户端在内部网桥上测试端口就绪和实际应答，同时检查受限文件、只读根、权限、PID 1 环境和日志。退出时只清理本次创建的测试容器、镜像标签和网络。

1. 在私有出题环境中选取模板并修改服务逻辑。保持入口和服务端口一致，新增构建文件时更新该题目录的 `.dockerignore` 与 `Dockerfile`。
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
  printf 'inventory.json images[] = %s@%s\n' "$image" "$digest"
  printf 'imageDigest = %s\n' "${digest#sha256:}"
)
```

- **靶机运维** 将第一行给出的完整 `仓库路径@sha256:摘要` 加入部署侧 `inventory.json` 的 `images` 数组，确保节点 `targets` 包含所需目标端口。按同一引用预先导入每个目标节点，核对摘要并更新准入配置。不要使用可变标签、本地镜像 ID 或压缩包校验值代替 manifest 摘要。
- **出题人员** 在后台选择「题库入库」或「本场临时题」，填写题名、题面和分类，选择动态环境。将第二行的 64 位小写十六进制值填入 `imageDigest`，选择协议、目标端口、内存档位和 Flag 规则。题库入库后，按需创建场次副本并设置计分规则。
- **试解与换版** 在隔离环境确认启动、访问、提交判题和回收。服务代码变更时重新构建并同步更新镜像清单与后台的题目版本。仅调整题面或计分等后台信息时，无需把它写入镜像。

## 许可

本仓库的模板和自检脚本采用 [MIT 许可证](LICENSE)，版权所有 © 2026 hujiayucc。基础镜像与第三方软件遵循各自的许可条款。
