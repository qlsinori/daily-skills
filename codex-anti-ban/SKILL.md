---
name: codex-anti-ban
description: Codex 防封禁配置。用户要求检查 Linux 上 Codex 或 ChatGPT 网络出口、DNS 泄露提示、洛杉矶系统时区与北京时间并存，或修复 Clash Verge 分流导致的飞书卡顿时使用。默认先只读诊断。
---

# Codex 防封禁配置

名字沿用用户叫法。目标是排查网络和时间配置，无法预测或保证账号状态。第三方评分、语言、时差和 WebRTC 提示不能单独证明账号风险。不要为提高评分而改语言、关闭浏览器安全功能或更换节点。

## 先建立基线

从本技能目录运行 `bash scripts/check.sh`。加 `--network` 才会访问 ChatGPT、飞书及本机 Mihomo 控制接口。记录基线和改后结果。缺少工具或接口时单列未验证项。浏览器控制台可用 `Intl.DateTimeFormat().resolvedOptions().timeZone` 核对当前窗口。对照用户实际使用的浏览器和客户端，独立 Chrome 的 TZ 不代表系统。

先确认用户要改的范围。只读请求到此为止。修改前在本机受限目录备份涉及的文件、活动配置标识、代理模式、时区和定时器。不要复制订阅、凭据、内网地址或完整日志到公开仓库。管理员验证交给本机系统提示，勿收集密码。避免重启网络、关闭应用、强杀进程或中断会议。

## 按域名分流

1. 检查 resolvectl status、/etc/resolv.conf、TUN 的 dns-hijack、当前订阅和运行中的规则。fake-ip 返回的 198.18 网段地址不能用于判断递归解析器。分别测系统、Mihomo 和实际浏览器。若有原检测页面，在同一窗口复查。
2. 在 Clash Verge 的 DNS 覆写里合并下列示例。先确认当前代理组确实叫 Proxy、两条 DoH 可用且节点域名能独立解析。保留已有公司域名策略、hosts、fake-ip-filter、节点解析器及 TUN 设置。避免把内网查询交给公网。仅在需要飞书国内直连时添加两条飞书策略和规则。

```yaml
dns:
  nameserver:
    - "https://1.1.1.1/dns-query#Proxy"
    - "https://1.0.0.1/dns-query#Proxy"
  nameserver-policy:
    "+.feishu.cn": ["https://dns.alidns.com/dns-query", "https://doh.pub/dns-query"]
    "+.feishucdn.com": ["https://dns.alidns.com/dns-query", "https://doh.pub/dns-query"]
```

在当前订阅的规则覆写 prepend 中加入缺失项，保留其他条目及企业策略优先级。

```yaml
prepend:
  - DOMAIN-SUFFIX,feishu.cn,DIRECT
  - DOMAIN-SUFFIX,feishucdn.com,DIRECT
```

3. 对比磁盘配置和当前运行状态。曾遇到热加载成功后磁盘运行文件仍保留旧 DNS。不能直接用旧文件覆盖内存。用对应版本的 mihomo -t 校验完整合并配置，优先通过客户端应用覆写。若无法确认合并内容或正在开会，先保留备份并说明未加载。
4. 复测新连接，核对飞书资源域名命中 DIRECT、公司 GitLab 仍解析到预期内网、ChatGPT 可访问。trace 的 loc 和 colo 仅反映本次 HTTP 请求。whoami.akamai.net 只采样一次解析路径。飞书根路径的 404 也能测握手和响应时间，不能证明消息、文档或登录成功。分别报告三次耗时和实际功能验证。

## 系统与桌面时间

仅在明确要求时用 timedatectl set-timezone America/Los_Angeles，检查自动时区、date 和 /etc/localtime。保留时间同步。不要手调时钟或写死 UTC 偏移。

- 核对 systemctl --user list-timers --all、crontab -l 和 Codex 自动化。对用户要求固定北京时间的日历任务，使用支持时区的调度器。例如 systemd 的 OnCalendar=*-*-* 12:00:00 Asia/Shanghai。用 systemd-analyze calendar 核对下一次触发。检查脚本内部日期计算。保留间隔任务和暂停状态。
- GNOME 46 顶栏单独显示北京时间时，优先使用兼容的 Shell 扩展，在日期菜单时钟更新后用 GLib 的 Asia/Shanghai 格式化标签，禁用时恢复原标签。保持系统和浏览器时区不变。扩展未加载时报告待登录验证。避免按屏幕像素反复显隐浮窗，曾导致两个时间交替闪烁。核对跨分钟、跨日及全屏切换。
- 若仍卡顿，分别看 /proc/pressure、线程状态和网络延迟。高负载可能包含大量 D 状态等待，不能据此断定飞书占满 CPU。记录来源与增长趋势，勿直接结束工作进程。

## 回滚与交付

若内网、代理或飞书回归，撤回本次新增规则并恢复原 DNS 覆写，重新校验和加载。按需恢复原时区及定时器，禁用本次安装的顶栏扩展。复测同一批目标。明确区分文件已写入、运行时已加载、重登后已验证。不要承诺消除全部 DNS 泄露或防止封禁。
