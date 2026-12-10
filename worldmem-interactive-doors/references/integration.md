# 代码、实验和回放入口

以下为 2026-12-10 验证过的查找线索，不是固定最新版本。先确认路径、远端、分支和实际入口，不能假设临时目录始终存在。

## 仓库与已验证基线

项目仓库：`gitlab.x2robot.com/vln-research/navarena`。
当时用户明确授权的交互分支：`feat/xuehua-interaction-demo`。
DSW 源码：`/mnt/cpfs/zbl-cpfs-new/USERS/flow/world-mem/xuehua-interaction-demo`。
SSH 别名曾为 `codex-dsw`；从当前 SSH 配置发现入口，不在 skill 中放密钥。

- `c449f205609668352b0432790957e2beeeea8377`：705 右侧光学宽度校准。
- `e399b0c3343a08bceb94a77d7729d8834b44ae2e`：705 下框修复。
- `df5c9b5`：预设机械臂碰撞保护及分段接近；用仓库核对完整 SHA。
- `7d38be1`：隔离的 direct-goal 导航参数配置；不是导航算法重写。

这些是历史证据，不用来替代实验启动时最新版本核验。当前新任务未授权功能分支时，按其仓库规则处理，不自行沿用历史豁免。

## 代码导航（相对项目根目录）

| 入口 | 用途 |
|---|---|
| `scripts/worldmem/interaction_demo/configs/xuehua7f-doors.json` | 多门标定配置，含单门 opt-in 光学校准 |
| `apps/web/services/worldmem-studio/worldmem_studio/rossim/articulated_doors.py` | Door、分离三角形、DoorSplats、宽度协方差拟合、下框、恢复原扫描 |
| `scripts/worldmem/interaction_demo/prepare_door_world.py` | 派生静态网格、地图和碰撞体素；记录源数据 hash |
| `scripts/worldmem/interaction_demo/robot_push.py` | 离线运动学机器人/指尖接触代理和 MuJoCo 生成流程，不是整机动力学 |
| `scripts/worldmem/interaction_demo/prepare_push.py` | 导出关节、底盘参考、门角与展开/收回阶段 |
| `apps/web/services/worldmem-studio/worldmem_studio/rossim/preset_push.py` | 运行时预设插值、起点门禁、底盘反馈、关节与碰撞保护 |
| 同目录 `door_runtime.py`、`robot_articulation.py`、`preset_limits.py` | 动态门扫掠、关节与全身几何、限位/速度 |
| `scripts/worldmem/interaction_demo/ros_navigation_flow.py`、`navigation_flow.py` | 调用原 NavigationPoint 服务并按阶段验收 |
| `scripts/worldmem/navsim/gpu_profile.py`、`dlc_full_task.sh` | 当前 GPU 配置、正式联调与采集入口 |
| `docs/xuehua-door-system-flow.md`、`docs/xuehua-door-right-gap.md` | 物理边界、完整流程、705 修复说明 |

测试入口：`apps/web/services/worldmem-studio/tests/test_articulated_doors.py`、`test_door_collision.py`、`test_door_runtime.py`、`test_preset_limits.py`，以及 `scripts/worldmem/interaction_demo/test_navigation_flow.py` / `test_navigation_recovery.py` / `test_door_geometry.py`。先检查依赖环境；模块导入通常需要 `packages/navarena-core`、`apps/web/services/worldmem-studio` 和 demo 目录。使用对应 Python，不根据命令是否存在猜测依赖齐全。

## 创建一次独立实验

1. 使用当前场景、源 world、配置运行 `prepare_door_world.py`，输出到不存在的新目录；核对源路径/快照 hash，不能把不同楼层 world 拼用。
2. 保存经过验证的动作预设及任务计划；明确门 ID、初态、对齐点、推门点、室内目标、容差、仿真预算、模块版本和内容 hash。
3. 新构建放不可变 release 目录。交互实验指针与正式仿真默认指针分离；不为了本门更新无关生产默认值。
4. 使用当前正式入口的 `NAVSIM_INTERACTION_WORLD/CONFIG/PRESET/PLAN/SCENE` 等实际支持项；启动前读取脚本，不盲目复用旧 build 的覆盖变量。
5. 预检失败立即退出且不占 GPU；已有任务不自行终止。启动后核对 sandbox 模块与主机渲染 worker 都加载了正确文件，再执行任务。
6. 端到端例子曾使用 DSW 四卡 A800、每卡 6 worker、0.45×、当前真机采样频率；这些是当时 profile 的结果。NPC 为隔离门实验关闭，不能据此改正式默认。

已验收的 705 例子：`dsw-705-door-right-20261210-v1`。四阶段成功、0 碰撞、门角约 86.9°、整车末端跨过门面约 0.3325 m；只说明该次受控实验，不能声称所有门都已端到端通过。

## 157 原生回放

保持传感器录像、RViz、episode、事件和版本信息一起封存。日志中的正式控制器调用与 Agent 推理区分：确定性编排没有调用 LLM 就不写成自主识门/规划。

当时平台接口为：

- `GET /api/agent-runs/robots/{identity}/bundles`
- `POST /api/agent-runs/robots/{identity}/import`，JSON 为 `{"name":"已发布的原生包文件名"}`
- `GET /api/agent-runs/robots/{identity}/imports/{import_id}`
- `GET /api/agent-runs/{run_id}/episodes/{episode_id}/replay`
- 页面 `/agent-runs/{run_id}/episodes/{episode_id}/replay`

先从已登记 DSW 机器人和当前 OpenAPI 核对，不硬编码旧 robot/import/run ID。仅在任务授权导入时调用写接口；原生包独占发布、相同内容可复用，不覆盖已有用户历史。传输状态 complete 后取得真实 run ID，再读回录像 hash 与控制事件。网页检查正常播放、定位关键阶段、RViz/传感器画面和记录；若检验倍速，等待两路视频完成 seek/解码，不把 currentTime 改变当成有画面。

案例证据本机曾保存于 `/home/qianliangshu/下载/705-door-right-fix-20261210/`（对比图、录像、版本、浏览器与整车验收）。这只是本地参考，不随 skill 上传实验数据。若目录已清理，从实验结果库找对应记录，而不是生成替代证据。
