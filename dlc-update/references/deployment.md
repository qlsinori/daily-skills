# 部署发现入口

以下为 2026-12-09 现场核验结果，用于缩小搜索范围，不是永久固定配置。不要把当时的 job ID 或 release 固化到更新流程。

## DSW 和共享队列

- 已配置 SSH 别名：`ssh -o ClearAllForwardings=yes codex-dsw`。该选项避免本机既有转发配置干扰；DSW 是控制与共享存储入口，不代表任务在 DSW 执行。
- 共享根目录：`/mnt/cpfs/zbl-cpfs-new/USERS/flow`，下文记作 `FLOW`。
- resident：`FLOW/DIFFIX3D+/spatial_understanding_resident.py`。
- 队列根：`FLOW/DIFFIX3D+/spatial_understanding_queues/by-job`。
- 当前 namespace 的 `queue_root(job_id)` 使用 `sha256-` 加 job ID UTF-8 字节的 SHA-256 十六进制摘要。先核对现行实现，再推导目标队列；不能套用旧槽位的 hash。
- 检查 `worker.json`、`ready/`、`running/`、归档回执与日志。CPFS 曾出现 `ESTALE`，可短暂有限次重新打开文件；持续失败应报告读取故障，不能把它直接解释为节点停止。
- resident 的 CLI 先读 `--help` 和当前源码；已验证的提交形式：

```text
python3 spatial_understanding_resident.py --queue-root QUEUE submit SCRIPT \
  --task-id UNIQUE_ATTEMPT_ID --cwd WORK_DIR --timeout-seconds WALL_SECONDS \
  --on-failure continue
```

提交会冻结脚本快照/哈希，不要认为修改源脚本就一定修改了已排队 payload。核对 manifest、源脚本及执行快照；需要替换时使用受支持的取消和重新提交，保留旧回执。相同题目的新尝试不覆盖旧结果。

## 正式仿真入口

- 发布根：`FLOW/worldmem-navsim/releases/current`；manifest：`RELEASE_MANIFEST.json`。
- SSH namespace：`scripts/worldmem/dlc_robot_namespace.py`，环境变量 `WORLDMEM_DLC_JOB_ID` 决定目标 ID。源码可能有过期的默认 ID，必须查实际 forced-command 环境，不能只读默认值。
- 批次入口：`scripts/worldmem/navsim_batch.py`；版本检查：`scripts/worldmem/navsim/release_guard.py` 中 `require_current`。
- 正式采集入口：`scripts/worldmem/navsim/collection/collect_formal.sh`；自动硬件配置：`scripts/worldmem/navsim/gpu_profile.py`。
- 现场源码工作树曾为 `FLOW/world-mem/navsim-fps-20261206`，分支 `feat/worldmem-nav-sim`。更新前核对实际分支、未提交内容与远端，不根据此记录切换或重置工作树。
- 组件构建位于 `FLOW/worldmem-navsim/nav_toolbox-builds/` 与 `memory-builds/`。nav_toolbox 的 `NAVSIM_PATCH.txt`、memory 的 `build.json`、任务配置与运行日志共同证明实际组件版本。复用构建或额外补丁应如实报告。

## 157 上有两套关联，必须一起核对

### 仿真机器人提交入口

- SSH：`ssh -o ClearAllForwardings=yes 10.136.29.157`；现场用户 `xchu`。
- 服务容器：`semantic-mapdb`。源码曾位于容器内 `/home/xchu/hydra_ws/hydra_custom/mapdb/service`；先检查实际容器挂载和配置来源。
- 持久数据根曾为 `/srv/semantic-mapdb/data/service_data`；机器人存储 `ssh_robots/robots.sqlite`，表 `robots`。优先经服务提供的管理接口读取/修改；数据库路径只作为定位信息，不能在未知 schema 和并发写入情况下直接修改。
- DSW `authorized_keys` 中曾以 `mapdb-worldmem-dlc-sim`、`mapdb-worldmem-dlc2-sim` 标记两个槽位，`mapdb-157-dsw` 是另一路。匹配单个标记并核验 forced-command，不输出整份文件或 key。
- 157 的 SSH 12324/12325 曾转发到同一个 DSW SSH，再由 forced-command 环境隔离 DLC namespace。因此新 job ID 不一定要求改 IP/端口；应更新真正决定目标节点的 ID/队列映射，并保留逻辑机器人记录及其历史归属。

### 模型训练页算力池

- 页面：`http://10.136.29.157:8899/nav-training`。
- 读取：`/api/nav-training/state`、`/api/nav-training/tasks`。
- 源码定位：`nav_training_dlc.py`、`nav_training_routes.py`。状态常在 `dlc.jobs`，含 `label`、`queue`、`dlc_job_id`、`host`、`alive`、`heartbeat_age_s`、`current_task`、`gpus`、`ready`、`running`。
- 已见配置覆盖：`MAPDB_NAV_TRAINING_DLC_ROBOT`、`MAPDB_NAV_TRAINING_DLC_QUEUE_ROOT`、`MAPDB_NAV_TRAINING_DLC_RESIDENT`、`MAPDB_NAV_TRAINING_DLC_WORK_ROOT`、`MAPDB_NAV_TRAINING_DLC_QUEUES`。字段格式、优先级、缓存刷新和是否需重载，以当前实现为准。
- `QUEUES` 顺序可能决定 DLC1/DLC2 标签或调度目标；替换前后逐项核对。机器人 SSH 通了不代表这个算力池配置也更新了。
- 如果页面显示“运行其他任务 collect-…”而不是“进行中的训练”，可能只是采集任务分类，并不代表没有任务。结合队列与实际运行日志判断。

## 已验证的边界案例

2026-12-09 用户给出的 DLC1 ID 与已有绑定相同；API 和网页显示既有采集正在运行，另一个重试已排队。正确处理是确认关联有效并复用队列，而不是重新提交、取消现有采集或无意义重启 157。新 ID 确实变化时仍须执行上述两套关联更新与验收。
