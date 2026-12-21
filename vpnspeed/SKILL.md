---
name: vpnspeed
description: 在 Linux Clash Verge / Mihomo 环境实测 VPN 节点上传、下载、ChatGPT 首字节时间和连接复用延迟，比较日本、美国等节点，排查 Codex Agent 响应慢。适用于节点测速、上传补测和 Agent 网络选线。
---

# VPN 测速与 Agent 诊断

## 测量

在本技能目录执行。依赖 Python 3、PyYAML、curl、verge-mihomo 和可写的 /dev/shm。脚本读取 Clash Verge Rev 默认配置中的内联节点，自动寻找当前用户的控制套接字。仅查询状态，使用临时独立内核和随机回环端口串行测速。仅上传随机字节，不发送本地文件、会话或认证信息。不要打印配置、订阅、节点密码或控制密钥。未获明确指示时不切换节点或修改系统代理。

```bash
python3 scripts/probe.py --list
python3 scripts/probe.py
python3 scripts/probe.py --match '日本-TY-3-|美国-US-2-' --rounds 2
python3 scripts/probe.py --tests up
```

- 按请求选择命令，避免重复跑全套。默认美日各匹配节点一轮，每节点约 4.5 MB 有效载荷，另有协议开销和套餐倍率。仅测延迟用 `--tests latency`。其他地区先用 `--list --match '地区正则'`，再指定同一正则实测。只有 provider、链式依赖或配置不兼容时说明覆盖范围，不能把未测节点报成故障。
- 比对前后 observed 中 codex 与 ChatGPT 各自的实时连接链。proxy 仅为 Proxy 组选择，缺少连接记录时标记实际出口未确认。TUN 开启时在传输期间检查原控制器 /connections 中测试内核的上游连接是否 DIRECT。发现二次代理时标注链路，不能当作单节点结果。不要输出原始连接清单。
- ChatGPT /cdn-cgi/trace 每轮请求 4 次。first_ms 为新连接首字节时间，reuse_ms 是其余成功且实际复用连接请求的中位数，reuse_n 为样本量。无复用样本、HTTP 异常、超时和部分传输单列。Cloudflare 上行 1.5 MB、下行 3 MB，Mbps 包含建连和响应等待，属于短传输有效速率。
- 对当前节点和领先候选追加 1–2 轮，按节点和指标汇总成功样本中位数、范围及失败次数。仅有单轮时说明样本有限。不同时间或不同目标的结果分开标注，不沿用旧排名。

## Agent 分析与反馈

先给当前实际路线、推荐节点和备选，再列节点、上行、下行、首次及复用延迟、失败情况。交互优先低延迟和成功率，大文件和图片关注上行，下载任务关注下行。相近时参考流量倍率。按 8 × 数据量（十进制 MB）÷ Mbps 估算秒数，说明假设。

用户关心 Agent 时，只在本机按当前线程 ID 定位 CODEX_HOME/sessions 下对应 rollout JSONL，默认 CODEX_HOME 为 ~/.codex。仅提取时间戳、事件类型、调用 ID 和 token 计数，勿回显会话内容。区分 function_call 和 custom_tool_call，按 call_id 配对输出，分别统计工具耗时和输出到下一次调用的间隔。排除跨轮、并行重叠、用户等待及不完整记录，注明样本数。仅当 token_count 的 last_token_usage 能与模型请求逐一对应时才估算有效输出速率，使用总输出 token 除以对应总等待秒数，包含推理和调度。日志不足就明确说明。

边缘端点首字节时间不代表模型首 token 时间。不要把上下文总量当作每轮上传量，也不要把带宽提升直接换算为 Agent 加速比例。未实测推理时限定结论为网络层，不自动发起计费模型请求。
