"""Read Clash Verge state, then benchmark isolated loopback listeners."""
import argparse
import json
import os
from pathlib import Path
import re
import socket
import statistics
import subprocess as sp
import tempfile
import time

import yaml

HOME = Path.home()
BASE = HOME / ".local/share/io.github.clash-verge-rev.clash-verge-rev"
TRACE = "https://chatgpt.com/cdn-cgi/trace"
SPEED = "https://speed.cloudflare.com/__"
CURL = ["curl", "-q", "-s", "--max-time", "15"]


def state(config):
    for path in (Path(f"/run/clash-verge-service/users/{os.getuid()}/verge-mihomo.sock"),
                 BASE / "verge-mihomo.sock"):
        if not path.is_socket():
            continue
        def get(endpoint):
            cmd = CURL + ["--noproxy", "*", "--unix-socket", str(path),
                          "-H", "@-", "http://localhost/" + endpoint]
            header = "Authorization: Bearer " + str(config.get("secret", "")) + "\n"
            return json.loads(sp.check_output(cmd, input=header.encode()))
        try:
            chains = set()
            for item in get("connections")["connections"]:
                m = item["metadata"]
                if m.get("process", "").lower() in ("codex", "chatgpt") and re.search(
                        r"(^|\.)(chatgpt\.com|openai\.com)$", m.get("host", "")):
                    chains.add((m["process"], *item["chains"]))
            return dict(proxy=get("proxies")["proxies"].get("Proxy", {}).get("now"),
                        observed=sorted(chains))
        except (KeyError, ValueError, sp.CalledProcessError):
            continue
    return {"controller": "unavailable"}


def measure(port, mode):
    cmd = CURL + ["--noproxy", "", "-x", f"http://127.0.0.1:{port}",
                  "-w", "%{http_code} %{num_connects} %{time_starttransfer} %{size_upload} %{size_download} %{time_total}\n"]
    data = None
    if mode == "latency":
        cmd += ["-o", os.devnull, TRACE] * 4
    elif mode == "up":
        data = os.urandom(1500000)
        cmd += ["-H", "Expect:", "-H", "Content-Type: application/octet-stream",
                "--data-binary", "@-", "-o", os.devnull, SPEED + "up"]
    else:
        cmd += ["-o", os.devnull, SPEED + "down?bytes=3000000"]
    proc = sp.run(cmd, input=data, capture_output=True)
    rows = [line.split() for line in proc.stdout.decode().splitlines()]
    if mode == "latency":
        warm = [float(r[2])*1000 for r in rows[1:] if r[:2] == ["200", "0"]]
        return dict(first_ms=round(float(rows[0][2])*1000) if rows and rows[0][0] == "200" else None,
                    reuse_ms=round(statistics.median(warm)) if warm else None,
                    reuse_n=len(warm), http=[r[0] for r in rows], curl=proc.returncode)
    size = len(data) if data else 3000000
    if not proc.returncode and rows and rows[0][0] == "200" and int(rows[0][3 if data else 4]) == size:
        return round(size * 8e-6 / float(rows[0][5]), 2)
    return dict(error=proc.returncode, http=rows[0][0] if rows else None)


def probe(nodes, args):
    with tempfile.TemporaryDirectory(dir="/dev/shm") as tmp:
        listeners = []
        for i, node in enumerate(nodes):
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            if any(l["port"] == port for l in listeners):
                raise SystemExit("Port conflict, retry")
            listeners.append(dict(name=f"test{i}", type="http", listen="127.0.0.1",
                                  port=port, proxy=node["name"]))
        config = dict(proxies=nodes, listeners=listeners)
        (Path(tmp) / "config.yaml").write_text(yaml.safe_dump(config))
        with sp.Popen(["verge-mihomo", "-d", tmp], stdout=sp.DEVNULL, stderr=sp.DEVNULL) as core:
            try:
                time.sleep(0.6)
                for n in range(args.rounds):
                    for listener in listeners:
                        if core.poll() is not None:
                            raise SystemExit("Isolated Mihomo failed to start or exited")
                        row = dict(node=listener["proxy"], round=n+1)
                        for mode in args.tests:
                            key = mode if mode == "latency" else mode + "_Mbps"
                            row[key] = measure(listener["port"], mode)
                        print(json.dumps(row, ensure_ascii=False), flush=True)
            finally:
                core.terminate()
                try:
                    core.wait(timeout=3)
                except sp.TimeoutExpired:
                    core.kill()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--match", default="日本|美国|🇯🇵|🇺🇸|东京|大阪|洛杉矶|(?i:\\b(?:JP|US)\\b)")
    parser.add_argument("--tests", nargs="+", choices=["latency", "up", "down"],
                        default=["latency", "up", "down"])
    parser.add_argument("--rounds", type=int, choices=range(1, 6), default=1)
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    config = yaml.safe_load((BASE / "clash-verge.yaml").read_text())
    nodes = [x for x in config.get("proxies", []) if re.search(args.match, x["name"])]
    print(json.dumps(state(config), ensure_ascii=False), flush=True)
    if args.list:
        print(json.dumps([x["name"] for x in nodes], ensure_ascii=False))
    elif not nodes:
        raise SystemExit("No matching inline proxies")
    elif any(x.get("dialer-proxy") for x in nodes):
        raise SystemExit("Chained proxies require their original routing dependencies")
    else:
        probe(nodes, args)
        print(json.dumps(state(config), ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except yaml.YAMLError:
        raise SystemExit("Invalid Clash YAML")
