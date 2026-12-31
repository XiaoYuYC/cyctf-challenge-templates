# Starlark 脚本派生 · 信标编号

配套容器为[信标调度](../flag-starlark/README.md)。在模板仓库运行 `./flag-starlark/preview.sh` 即可用合成输入试玩。下面的脚本填入平台后台，容器仅接收其运行结果。

本例为每个参赛单位和启动版本生成带有 `beacon-` 标记的编号。脚本由平台在沙盒中运行，题目容器无需安装 Starlark。

## 后台填写

1. 在「Flag 预演」选择「Starlark 脚本派生」(`starlark`)，判题方式选「精确匹配」，勾选「区分大小写」。
2. 将下方完整函数粘贴到「Starlark 派生脚本」(`script`)，保留缩进。该模式需要函数返回含外层标识的完整字符串。

```python
def gen_flag(ctx):
    scope = "beacon-v1:" + ctx["unit_hash"] + ":" + str(ctx["launch_version"])
    tag = hmac_sha256_hex(ctx["seed_hex"], scope)
    return "CYCTF" + "{beacon-" + tag[:32] + "}"
```

3. 将样本数设为 3，手动点击「实时预演」。检查脚本摘要和每行的格式校验。内部内容应为 `beacon-` 加 32 位小写十六进制字符。重复预演同一规则时，同一合成单位和启动版本的结果应保持一致。

## 修改规则时注意

- `unit_hash` 是参赛单位的派生标识，`launch_version` 是启动版本。示例用平台的内置函数处理这些输入。不要把 `seed_hex`、原始单位标识或其他密钥材料直接拼进结果。
- 可修改 `beacon-` 和 `beacon-v1:` 来区分自己的题目主题。保留 `gen_flag(ctx)` 入口以及平台要求的外层标识。内部限 1 至 100 个可打印 ASCII 字符，不含空白及花括号。
- 脚本最大 16 KiB，每次执行最多 100,000 步，时限 50 毫秒。不能读文件、联网、读取时钟或依赖外部随机源。
- 平台会对 100 个合成单位执行预检，并检查同一单位的 3 个启动版本。固定返回值、格式错误或版本间结果相同都会导致预检失败。

预演通过后，在动态题的「Flag 规范」中填写同一脚本，核对脚本摘要。不要将脚本或预演结果写入 Dockerfile 或 Compose。

[返回模板与后台录题指南](../README.md)
