#!/usr/bin/env bash
set -u
case "${1:-}" in
  ""|--network) ;;
  *) echo "Usage: bash check.sh [--network]" >&2; exit 2 ;;
esac
date '+%F %T %Z %z'
readlink -f /etc/localtime
TZ=Asia/Shanghai date '+Beijing %F %T %z'
for resource in cpu memory io; do
  if [[ -r /proc/pressure/$resource ]]; then
    echo "$resource"; head -1 "/proc/pressure/$resource"
  fi
done
ps -e -o stat=,comm= | awk '$1~/^D/{n++;if($2=="bwrap") b++}END{print "D",n+0,"bwrap",b+0}'
[[ ${1:-} == --network ]] || exit 0
sock="/run/clash-verge-service/users/$(id -u)/verge-mihomo.sock"
if [[ -S $sock ]]; then
  curl -q -fsS --noproxy '*' --max-time 6 --unix-socket "$sock" 'http://localhost/dns/query?name=whoami.akamai.net&type=A' |
    python3 -c 'import json,sys; d=json.load(sys.stdin); print("DNS sample", [a["data"] for a in d.get("Answer",[]) if a["type"]==1] or "unknown")' || echo 'DNS unavailable'
else
  echo 'Mihomo socket unavailable'
fi
curl -q -fsS --max-time 8 https://chatgpt.com/cdn-cgi/trace | grep -E '^(loc|colo)=' || echo 'Trace unavailable'
for host in internal-api-lark-api.feishu.cn lf-package-cn.feishucdn.com; do
  for i in 1 2 3; do
    curl -q -sS --max-time 8 -o /dev/null -w "$host %{http_code} TLS=%{time_appconnect} total=%{time_total}\n" "https://$host/"
  done
done
