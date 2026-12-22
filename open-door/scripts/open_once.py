"""One local request to a pre-bound gateway. Never discover or retry devices."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import time

ROOT = Path.home() / ".config" / "door-ip-probe"


def private(path):
    st = path.lstat()
    if path.is_symlink() or st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise ValueError


def binding():
    private(ROOT)
    for name in ("primary.json", "hikvision.json"):
        private(ROOT / name)
    target = json.loads((ROOT / "primary.json").read_text())
    item = json.loads((ROOT / "hikvision.json").read_text())[target["ip"]]
    if any(item[k] != target[k] for k in ("ip", "port", "door")):
        raise ValueError
    if item["door"] != 1 or item["port"] != 8000:
        raise ValueError
    runtime = Path(target["runtime"]).resolve(strict=True)
    private(runtime)
    private(runtime / "gateway")
    digest = hashlib.sha256((runtime / "gateway").read_bytes()).hexdigest()
    if digest != target["gateway_sha256"]:
        raise ValueError
    for key in ("ip", "user", "password"):
        v = item[key]
        if not isinstance(v, str) or not 0 < len(v.encode()) < 64 or any(c in v for c in "\r\n\0"):
            raise ValueError
    return runtime, item


def invoke(runtime, item, check, guard):
    action = "health" if check else "confirmed-open"
    data = b"" if check else "{ip}\n{user}\n{password}\n{port} {door}\n".format(**item).encode()
    started = time.monotonic()
    # The child retains the lock until SDK cleanup completes, even after an early reply.
    child = subprocess.Popen(
        [str(runtime / "gateway"), action], cwd=runtime, start_new_session=True,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        env={"LD_LIBRARY_PATH": str(runtime)}, pass_fds=(guard.fileno(),))
    acknowledged = False
    try:
        child.stdin.write(data)
        child.stdin.close()
        end = started + 17
        buf = b""
        while time.monotonic() < end and len(buf) < 4096:
            if not select.select([child.stdout], [], [], max(0, end-time.monotonic()))[0]:
                break
            chunk = os.read(child.stdout.fileno(), 4096)
            if not chunk:
                break
            buf += chunk
            if (b"ready" if check else b"accepted") in buf.split(b"\n")[:-1]:
                acknowledged = True
                elapsed = round((time.monotonic()-started)*1000)
                msg = "绑定与 SDK 正常，未登录、未开门" if check else "门禁 1 已接受一次开门指令"
                print(f"{msg}（{elapsed} ms）")
                return 0
            for line in buf.split(b"\n")[:-1]:
                stage, _, code = line.partition(b" ")
                if stage in (b"init", b"login", b"control") and code.isdigit():
                    acknowledged = True
                    reason = {b"init":"初始化失败", b"login":"登录失败", b"control":"开门未确认"}[stage]
                    print(f"{reason}，SDK 错误码 {code.decode()}。不重试。")
                    return 1
        print("未收到可靠回执，请现场核对。不要重试。")
        return 1
    finally:
        if not acknowledged:
            if child.poll() is None:
                child.kill()
            child.wait()


def main():
    if sys.argv[1:] not in (["--open-once"], ["--check"]):
        print("请选择 --check 或明确授权的 --open-once。未执行。")
        return 2
    try:
        runtime, item = binding()
        with (ROOT / ".primary.lock").open("a") as guard:
            try:
                fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                print("门禁正在处理上次请求，本次未发送。")
                return 1
            return invoke(runtime, item, sys.argv[1] == "--check", guard)
    except (KeyError, TypeError, ValueError, OSError):
        print("本机绑定、权限或执行异常，未确认开门。请检查本机配置，不重试。")
        return 1


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(main())
