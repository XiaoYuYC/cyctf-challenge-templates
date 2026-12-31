"""独立题目模板的 Docker 合规测试。由 verify.sh 管理资源生命周期。"""
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys

NAMES = ("web-nginx", "web-python", "web-node", "web-php", "pwn-tcp", "crypto-tcp",
         "flag-leet", "flag-wordlist", "flag-starlark")
LITERAL = re.compile(rb"CYCTF\{[^{}\r\n]{1,100}\}")
ROOT = Path(__file__).resolve().parents[2]
CLIENT = "python:3.13-alpine@sha256:2dafa4c95926379dcc636436837cce19e084c7c42cf65f141e011529febca06e"
PROBE = Path(__file__).with_name("probe.py").read_bytes()


def require(ok, message):
    if not ok:
        sys.exit(message)


def docker(*args, **kwargs):
    return subprocess.run(["docker", *args], stdout=subprocess.PIPE, check=True, **kwargs).stdout


def check_compose(name):
    """仅校验本地调试编排。完整沙盒约束由 verify() 的 docker run 独立执行。"""
    target = 9000 if name.endswith("-tcp") else 8080
    env = os.environ.copy()
    env.pop("CYCTF_FLAG", None)
    env.pop("CHALLENGE_PORT", None)
    # 先验证默认端口和未赋值的输入，再验证环境透传及仅宿主机端口变化。
    for published in (target, target + 10000):
        if published != target:
            env.update(CHALLENGE_PORT=str(published), CYCTF_FLAG=secrets.token_hex(16))
        data = json.loads(docker("compose", "--env-file", os.devnull, "-f",
                                 str(ROOT / name / "docker-compose.yml"),
                                 "config", "--format", "json", env=env))
        require(set(data["services"]) == {"challenge"}, "每个模板只能包含 challenge 服务")
        service = data["services"]["challenge"]
        build = service.get("build") or {}
        require(build.get("context") and Path(build["context"]).resolve() == ROOT / name
                and build.get("dockerfile", "Dockerfile") == "Dockerfile"
                and not build.get("dockerfile_inline"), "必须使用本题目录和 Dockerfile 构建")
        require(service.get("environment") == {"CYCTF_FLAG": env.get("CYCTF_FLAG")},
                "Compose 只能透传 CYCTF_FLAG，不能写入固定值")
        require(not any(service.get(k) for k in ("privileged", "volumes", "volumes_from", "network_mode"))
                and all(service.get(k) is None for k in ("command", "entrypoint", "user", "healthcheck")),
                "Compose 禁止特权、挂载、网络模式或镜像运行参数覆盖")
        ports = service.get("ports") or []
        require(len(ports) == 1 and ports[0].get("host_ip") == "127.0.0.1"
                and ports[0].get("protocol", "tcp") == "tcp" and ports[0].get("target") == target
                and str(ports[0].get("published")) == str(published),
                f"Compose 只能在 127.0.0.1 发布本题 TCP 端口 {target}，须支持 CHALLENGE_PORT")
    return target


def build(run, name):
    template = ROOT / name
    for path in template.rglob("*"):
        require(not path.is_symlink(), "题目目录不能依赖符号链接")
        if path.is_file():
            require(not LITERAL.search(path.read_bytes()), f"{path.name} 疑似包含硬编码答案")
    port = check_compose(name)

    image = f"{run}:{name}"
    docker("build", "--quiet", "--platform", "linux/amd64", "--network", "none",
           "-t", image, name)
    meta = json.loads(docker("image", "inspect", image))[0]
    cfg = meta["Config"]
    require((meta["Os"], meta["Architecture"]) == ("linux", "amd64"), "镜像架构错误")
    require(cfg["User"] == "65532:65532" and not cfg.get("Volumes")
            and cfg["Entrypoint"] == ["/app/entrypoint.sh"]
            and set(cfg["ExposedPorts"]) == {f"{port}/tcp"}, "镜像用户、卷、入口或端口不合规")
    probe = (cfg.get("Healthcheck") or {}).get("Test", [])
    require(len(probe) == 2 and probe[0] == "CMD-SHELL"
            and probe[1].startswith("unset CYCTF_FLAG;")
            and f"127.0.0.1 {port} " in probe[1], "镜像就绪探针与服务端口不匹配")
    require(not any(k.startswith("CYCTF_FLAG=") for k in cfg.get("Env") or []),
            "镜像不得预设 CYCTF_FLAG")
    history = docker("history", "--no-trunc", "--format", "{{.CreatedBy}}", image)
    require(not LITERAL.search(history + json.dumps(cfg).encode()), "镜像元数据含硬编码答案")
    return image, str(port)


def check_filesystem(container):
    # 从未注入输入的只读容器扫描完整文件系统，不落盘、不打印匹配内容。
    # 合法答案最长 107 字节，保留跨读取块的边界。
    tail = b""
    found = False
    with subprocess.Popen(["docker", "export", container], stdout=subprocess.PIPE) as stream:
        while chunk := stream.stdout.read(1024 * 1024):
            data = tail + chunk
            found = found or bool(LITERAL.search(data))
            tail = data[-106:]
        require(stream.wait() == 0, "无法检查镜像文件系统")
    require(not found, "镜像文件系统疑似包含硬编码答案")


def check_runtime(container, value):
    # /proc 读取失败也算失败，不能把没有读权限当成已清除。
    env = docker("exec", container, "cat", "/proc/1/environ")
    require(b"CYCTF_FLAG=" not in env and value not in env, "PID 1 环境未清理")
    require(value not in docker("exec", container, "cat", "/proc/1/cmdline"), "命令行残留输入")
    require(value not in docker("logs", container, stderr=subprocess.STDOUT), "日志残留输入")
    docker("exec", container, "sh", "-ec", r"""
        test "$(id -u):$(id -g)" = 65532:65532
        test "$(stat -c '%a:%u:%g' /tmp/cyctf-flag)" = 400:65532:65532
        test "$(df -k /tmp | awk 'END {print $2}')" = 16384
        grep -Eq '^CapEff:[[:space:]]+0+$' /proc/1/status
        grep -Eq '^NoNewPrivs:[[:space:]]+1$' /proc/1/status
        grep -Eq '^[^ ]+ / [^ ]+ ro(,| )' /proc/1/mounts
        if touch /app/.write-test 2>/dev/null; then exit 1; fi
    """)
    stored = docker("exec", container, "sha256sum", "/tmp/cyctf-flag").split()[0]
    require(stored == hashlib.sha256(value).hexdigest().encode(), "受限文件内容不匹配")


def synthetic_inputs(name):
    # 第一组模拟后台模式，第二组验证特殊字符在入口和响应之间原样保留。
    if name == "flag-leet":
        body = "".join(secrets.choice((c, c.upper())) for c in "orbit_across_the_quiet_bay")
    elif name == "flag-wordlist":
        words = ("ivy", "gale", "reed", "wave", "dove", "sand", "rain", "pine")
        body = "_".join("-".join(secrets.choice(words) for _ in range(3)) for _ in range(2))
    elif name == "flag-starlark":
        body = "beacon-" + secrets.token_hex(16)
    else:
        body = secrets.token_hex(16)
    for payload in (body, secrets.token_hex(16) + "!$%|~<&>\"'"):
        yield "CYCTF" + "{" + payload + "}"


def verify(run, name):
    print(f"[{name}] 构建 linux/amd64 并验证沙盒契约", flush=True)
    image, port = build(run, name)
    limits = ["--platform", "linux/amd64", "--label", f"cyctf.verify={run}",
              "--network", run, "--user", "65532:65532", "--read-only",
              "--cap-drop", "ALL", "--security-opt", "no-new-privileges:true",
              "--tmpfs", "/tmp:rw,nosuid,nodev,noexec,size=16m,mode=1777",
              "--memory", "256m", "--memory-swap", "256m", "--cpus", "0.5",
              "--pids-limit", "64"]
    empty_name = f"{run}-{name}-empty"
    empty = subprocess.run(["docker", "run", "--name", empty_name, *limits, image],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
    require(empty.returncode == 64, "未注入输入时入口应拒绝启动")
    check_filesystem(empty_name)
    docker("rm", empty_name)

    puzzles = set()
    for value in synthetic_inputs(name):
        # 只向受测容器注入一次性合成值，既不传命令行明文，也不回显响应。
        expected = hashlib.sha256(value.encode()).hexdigest()
        container = docker("run", "-d", *limits, "--env", "CYCTF_FLAG", image,
                           env={**os.environ, "CYCTF_FLAG": value}).decode().strip()
        try:
            host = docker("inspect", "--format",
                          "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
                          container).decode().strip()
            require(host, "实例未接入测试网桥")
            fingerprint = docker("run", "--rm", "-i", *limits, "--entrypoint", "python3", CLIENT,
                                 "-IB", "-", name, host, port, expected, input=PROBE, timeout=60)
            if name.startswith("flag-"):
                require(re.fullmatch(rb"[0-9a-f]{64}\n", fingerprint), "缺少互动题题面指纹")
                require(fingerprint not in puzzles, "更换合成输入后题面未变化")
                puzzles.add(fingerprint)
            check_runtime(container, value.encode())
        finally:
            docker("rm", "-f", container)
    print(f"[{name}] 通过 · 端口 {port} · 两组动态响应 · 权限及环境清理", flush=True)


if __name__ == "__main__":
    run_id, *selected = sys.argv[1:]
    require(re.fullmatch(r"cyctf-verify-[a-f0-9]{24}", run_id), "请使用 .github/scripts/verify.sh")
    require(set(selected) <= set(NAMES), "未知模板，可选值为 " + "、".join(NAMES))
    network = json.loads(docker("network", "inspect", run_id))[0]
    require(network["Internal"] and network["Driver"] == "bridge", "需要隔离的内部网桥")
    if subprocess.run(["docker", "image", "inspect", CLIENT],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        docker("pull", "--platform", "linux/amd64", CLIENT)
    for template_name in selected or NAMES:
        verify(run_id, template_name)
