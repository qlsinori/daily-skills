# 现场入口与判定案例

以下路径为 2026-12-11 核验的发现入口，job ID、源码目录、分支和发布指针均可能变化。

- 157：`http://10.136.29.157:8899/api/nav-training/state`，节点通常在 `dlc.jobs`；同时核对逻辑槽位、job ID、host、queue、alive、heartbeat_age_s、current_task、ready/running。必要时参考已安装 `dlc-update` 的部署入口说明，不为查询修改映射。
- DSW：`ssh -o ClearAllForwardings=yes codex-dsw`。
- 共享根 `FLOW=/mnt/cpfs/zbl-cpfs-new/USERS/flow`。
- resident：`FLOW/DIFFIX3D+/spatial_understanding_resident.py`；队列：`FLOW/DIFFIX3D+/spatial_understanding_queues/by-job/sha256-<job ID 的 SHA256>`。先核对现行 namespace 实现。
- 心跳：`QUEUE/status/worker.json`。任务目录：`running/`、`ready/`、`archive/<状态>/`。归档成功实际曾命名 `succeeded`，不要只查 `completed`；枚举真实目录。
- 冻结任务目录含 `manifest.json`、`command.sh`、`output.log`、`started.json`；归档含 `receipt.json`。只读解析引用路径，不能执行 command.sh。
- 独立批次：`FLOW/worldmem-navsim/collections/<任务>/outbox/<job>/status.json`、`execution-config.json`、`experiment-versions.json`。状态里的 result_dir 指向结果。版本清单可能标注 planned，应继续核对执行快照及运行启动日志。
- 正式组采集：`FLOW/sim-sft-20261204/collect/<TAG>/collect.log`，计划 `collect/plans/*.json`，常见结构 `plan.items`；每组状态在 `simeval/collect_<TAG>_gN/outbox/<job>/status.json`。质量清单和逐题数据沿 result_dir 查找，避免全盘递归扫大媒体目录。
- `releases/current` 是正式指针，未必等于分支最新，更未必等于正在运行任务的版本。曾用分支：仿真器 `feat/worldmem-nav-sim`、nav_toolbox `feat/worldmem-simulator`、记忆模块 `dev_gavin`。必须用实际任务清单验证，不能拿另一个模块的 develop 分支比较。
- 157 导入查询入口 `/api/agent-runs/robots/<robot_id>/imports/<import_id>`；会话和包列表可从该 robot 的 `/sessions`、`/bundles` 查询。仅请求下载或复制文件不代表已经完成导入。

CPFS 可能短暂 ESTALE：重新打开文件有限次重试，持续失败报告“读取故障”，不能据此判定节点停止。读取过大的 JSON/日志时保存到报告目录后提取字段，避免输出截断导致遗漏。

## 已遇到的计数陷阱

- `collect-f1` 原计划 70 题，完成 11+8+6=25 题后遇到 STOP 文件，整体 exit 0；正确报告 25/70，剩余 45 不自动列入 ready。
- `collect-d1` 前六组确认执行 90 题，另有中断组数量未知，总执行至少 90 题；只有三组共 45 题发布，其余组环境异常隔离；不能把 90 写成 90 条可训练。
- `collect-d2` 被取消时前三组已发布 25 题，第四组监控显示 10 题执行完成但没有正常发布回执；监控显示总执行至少 35 题（额外 10 题待逐题核验），与已确认发布 25 题要分开。
- DLC2 `idle_with_gpu_load` 可显示 8 卡约 90% 使用率，同时 current_task=null、ready/running 为空；这是保活，不是采集速度快。

这些是口径示例，不是未来查询的默认结果。
