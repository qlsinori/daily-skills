# WorldMem/NavSim 版本入口与失误案例

以下入口来自 2026-12-09 的核查，可能迁移。先读取现场配置；不要把这里的 commit 或路径作为永久默认值。

## 已知环境入口

可通过已有 SSH 别名 `codex-dsw` 检查共享存储。根目录曾为 `/mnt/cpfs/zbl-cpfs-new/USERS/flow`：

| 内容 | 相对根目录的查找位置 |
|---|---|
| 仿真源码 | `world-mem/navsim-normal-fps-fix-20261207`，当时目标分支 `feat/worldmem-nav-sim` |
| Agent 仿真源码 | `worldmem-agent-test/source/nav_toolbox-worldmem-sim`，当时目标分支 `feat/worldmem-simulator` |
| 仿真发布指针 | `worldmem-navsim/releases/current` |
| Agent 安装包指针 | `worldmem-navsim/nav_toolbox-builds/current` |
| 节点/默认配置 | `worldmem-dlc/navsim-config.json`、`worldmem-dlc-2/navsim-config.json`、`worldmem-navsim/platform-default/navsim-config.json` |
| Agent 构建入口 | 仿真源码中的 `scripts/worldmem/navsim/build_nav_toolbox.sh`，先读其当前用法与依赖 |

在配置和脚本中定位 `NAVSIM_NAV_TOOLBOX_BUILD` 等真实覆盖项。memory 的构建路径从当前配置发现，不从历史 build ID 猜测。三份默认配置分别检查，不能假定 DLC1、DLC2 和平台共享同一字段值。

注意实际 Agent 包可能是硬链接基底加局部替换，不是单一 commit 的完整构建。检查 `NAVSIM_PATCH.txt` 和产物内容；历史包曾保留 `NAVSIM_EGRESS=1` 的出口代理适配。升级时明确哪些补丁仍需要，并验证兼容性，不能直接去掉。

## 本次漏升级的具体机制

- 2026-12-09 的连续 10 题使用仿真器 `265f925b` 与 Agent `sim-b9f8b2f7-np`。只更新仿真器发布指针，没有同步核对独立 Agent 构建和配置。
- 随后核对目标 Agent 分支 `feat/worldmem-simulator`，其 HEAD 为 `d6093fe7`，比旧 Agent 的基底 `b9f8b2f7` 多 9 个提交；旧安装包不能称为最新 Agent。
- 仿真器下一版 `2dd4a00f` 在该连续实验启动后发布。本轮固定旧仿真版本属于保证复现性的正常行为，不应与漏升级 Agent 混为一谈。
- 同仓库另有 `feat/rsi` 等分支。它们有更新并不证明可以直接替换仿真分支，也不授权自动合并其他会话的代码。

可复用的教训是：复制旧脚本会复制旧版本覆盖，`current` 只是指针，排队会拉长提交与执行的时间差，已运行进程仍持有旧代码。逐层核验并留下运行时证据才能区分这些情况。
