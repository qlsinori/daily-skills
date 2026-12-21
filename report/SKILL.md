---
name: report
description: Summarize work completed during a recent date range by reading matching local Codex, Cursor, and Claude Code transcripts and relevant records on configured SSH servers, not only the current conversation. Use when the user invokes /report or $report, asks for a daily, multi-day, weekly, monthly, or custom-range work report, or wants recent Codex-assisted work consolidated with duplicate sessions removed and organized by importance, difficulty, actions, and outcomes.
---

# Work Report

Build an evidence-based work report from the user's Codex, Cursor, and Claude Code session history. Keep all discovery read-only.

## Apply user feedback and destination format

For this user's reports, use concise academic project language: clear research objects, methods, and verified results, without obscure vocabulary, internal jargon, colloquial titles, or defensive qualifications. Read [references/report-style.md](references/report-style.md) for the preferred format, examples, and revision checks.

When updating an existing report, inspect the preceding completed report in the destination first. Inherit its date container, heading levels, numbering, bold emphasis, paragraph/list structure, placement of images and open issues, and native figure-caption style. Keep one caption per image, preserve image sizing, and check for nested image blocks before removing old caption paragraphs. Explicit user corrections and a leadership template the user asks to adopt take precedence over the old template and generic defaults. The currently adopted structure is item → progress → supporting detail: start each item with its actual status and verified milestone or quantitative result, then explain methods and evidence. Do not force a table or invent completion percentages. Keep accepted exclusions, section order, emphasis, and length constraints through later revisions.

The user requests timely skill updates during report iteration. After each batch of corrections, update the reusable report guidance in the same turn, compare the revision with both the prior draft and reference format, and verify the written result. Preserve task-specific facts and decisions in the working evidence ledger rather than turning them into permanent rules. Synchronize relevant skill edits to `https://github.com/qlsinori/daily-skills` under the user's standing Git instructions; do not describe an unpushed change as synchronized.

## Weekly report requirements for this account

- For the scheduled Beijing 02:00 Feishu update, Monday closes the previous week. Collect from the previous Monday 00:00 through the trigger, including Sunday and early Monday, and update that previous row. On Tuesday through Sunday start on the current Monday. Deduplicate any overlap by experiment and outcome. Apply this convention only to the scheduled update or an explicitly requested carryover.
- Recheck pending experiments in the prior report against completed summaries, per-request data and acceptance evidence up to the cutoff, including late results. Replace stale intermediate figures in the originating row. Keep distinct runs and invalidated batches separate. A completed run is not evidence of correct answers or valid trajectories.
- For leadership reports, lead each topic with its verified result. Follow with the method and only the comparisons or limitations needed to interpret it. Remove the operational chronology. More detail means stronger quantitative evidence.
- Actively illustrate key findings. Use inspected source images or plot verified data with units and comparable baselines. Place each figure beside its topic with the reference report’s native caption style. Verify figures and captions after writing. Never fabricate an illustration of an experimental outcome.

## Resolve the reporting period

- Use explicit start and end dates when provided.
- Interpret “上周” as the previous complete Monday–Sunday week in the user's timezone.
- Interpret “本周” as Monday through today in the user's local timezone.
- Interpret “最近 N 天” as N calendar dates including today.
- Default to the latest 7 calendar dates when no period is provided, and state that assumption.
- Use the timezone from the environment context. Fall back to the system timezone.

## Collect the complete history

Run `scripts/collect_work_history.py` from this skill directory with the resolved dates and timezone. Start with the digest Markdown format. The default report invocation also enables the Cursor and Claude Code collectors:

```bash
python3 <skill-directory>/scripts/collect_work_history.py \
  --start YYYY-MM-DD \
  --end YYYY-MM-DD \
  --timezone Area/City \
  --include-cursor \
  --include-claude \
  --claude-root ~/.claude/projects \
  --cursor-root ~/.cursor/projects \
  --all-ssh-hosts \
  --ssh-config ~/.ssh/config \
  --format markdown \
  --output <temporary-directory>/work-history.md
```

The script reads the local Codex index and sessions, local Cursor agent transcripts under `~/.cursor/projects/**/agent-transcripts/`, and matching remote Cursor agent transcripts from every concrete `Host` in the configured SSH file. Remote roots default to `~/.cursor/projects` and `~/.codex/sessions`; pass `--remote-cursor-root` to add a known server-side transcript root. Cursor collection is restricted to `.jsonl`, `.md`, and `.txt` files under `agent-transcripts` whose content matches semantic-map keywords and whose file timestamp or embedded date falls in the report range. It does not read Cursor caches, terminal dumps, agent-tool logs, databases, `auth.json`, configuration secrets, shell history, unrelated documents, email, calendar, or chat applications unless the user explicitly adds them.

The remote scan is read-only and uses non-interactive SSH with a short connection timeout. Every inaccessible host is listed as an access limitation rather than treated as evidence. SSH aliases pointing to the same server may produce mirrored records; merge those records with the normal duplicate-session pass. “All servers” means all concrete hosts visible in the selected SSH config, not arbitrary network discovery.

## Claude Code collection and attribution

The collector reads local `~/.claude/projects/**/*.jsonl` and, with the SSH options above, `~/.claude/projects/**/*.jsonl` on each configured host. Add `--claude-root` or `--remote-claude-root` for known custom `CLAUDE_CONFIG_DIR/projects` locations. Include all date-matching Claude project sessions; do not restrict Claude collection to semantic-map keywords, which would omit research and other project work.

Use each record's explicit `timestamp` converted to the reporting timezone. File modification times, dates quoted in prose, and compaction timestamps do not establish when copied work happened. Read user/assistant text only; ignore thinking, tool payloads, API-request logs, credentials, settings, shell snapshots, and file-history. Inspect tool results only when a specific material claim requires corroboration, without exposing secrets. Compaction/meta summaries are context, not new completion evidence. Preserve subagent branches separately in the evidence ledger and merge their contributions into their parent work item without double counting.

Retain `sessionId`, transcript path, `cwd`, message timestamps, and assistant `message.model` per outcome. A recorded model identifier is not proof of the underlying provider when a proxy rewrites models; disclose unverified routing. Do not infer Claude models merely from Claude Code. The collector retains every dated assistant text, since streaming records can have no final stop marker; distinguish plans/progress from completed results by reading the context. JSON `messages` includes progress and per-message models; the Markdown digest includes progress as well as final outcomes.

Label each contribution `Claude Code·本地（<recorded model>）` or `Claude Code·<host>（<recorded model>）`, separate from its deployment target. Deduplicate mirrored session IDs, repeated message UUIDs, copied prefixes, and compaction context while preserving unique branches. Do not merge separate sessions solely because they share a topic. Record missing roots, inaccessible hosts, and undated evidence as limitations in the ledger and surface any limitation that materially affects a reported conclusion.

## Default data-source profile

For this user, the following sources are part of the default report scope and do not need to be restated for every report request:

- **Local Codex history:** all matching local Codex sessions in the requested date range, including sessions routed through CC-Switch providers such as DeepSeek or Kimi. These are normally stored in the same `~/.codex/sessions/**/*.jsonl` tree; identify the provider from session turn metadata rather than assuming a separate transcript directory.
- **Claude Code history:** date-matching local and remote Claude Code project transcripts are included by default, including implementation, research, debugging, documentation, and review work. Apply the collection and attribution rules above.
- **Local Cursor history:** matching Cursor agent transcripts under `~/.cursor/projects/**/agent-transcripts/`, including the semantic-map service work performed from memory-module worktrees. Read user requests and outcome-bearing assistant text; ignore terminal/tool chatter unless it is the only evidence of a material result.
- **CC-Switch metadata:** inspect `~/.cc-switch/logs/` read-only only to confirm provider routing and time coverage. Treat these logs as routing metadata, not as independent work evidence; do not expose keys, request payloads, or credentials.
- **Remote SSH work context:** the SSH-accessible project directories, logs, commits, task notes, and Codex/session records related to the user's ongoing work. Inspect read-only and select only material relevant to the report period and project themes.
- **Remote Cursor history:** on every concrete SSH host from the selected config, inspect the server-side Cursor agent-transcript roots for semantic-map service work. Search terms include `语义地图`, `语义建图`, `semantic map`, `semantic_mapping`, `memory_module`, `hydra_custom`, `mapdb`, and `建图服务`; add project-specific terms with `--semantic-keyword` when needed.
- **Feishu semantic-map and annotation context:** the user's relevant Feishu group conversations, documents, Wiki pages, and linked project materials concerning semantic mapping, annotation, dataset quality, and related delivery work. The standing context includes `语义地图建图专项测试`, `语义建图小组`, `语义地图-目标检测-图片标注任务`, the daily-report Wiki, and the semantic-map operating guide; follow related links and conversation history when accessible.

Use this default source profile automatically. Do not ask the user to repeat these sources. The user can narrow or override it with instructions such as “只看本地会话” or “不读取飞书”。 If a default source is unavailable, partially accessible, or contains only requests without completion evidence, state that limitation and do not fill the gap by inference. Merge duplicate reports or mirrored session tails across local Cursor, remote Cursor, Codex, Claude Code, and Feishu sources while retaining unique implementation evidence.

Do not search unrelated chats, other people's private conversations, or unrelated server directories. Other linked sources are included only when the user names them or provides a link and the available connector/authentication can access them.

Inspect every included session. Use `--session-id <id>` to produce a focused extract when a session is too large or an outcome needs closer inspection. Use `--detail full` only when the digest omitted necessary evidence.

When the user mentions DeepSeek, Kimi, CC-Switch, or another alternate model, search both Codex session metadata and the local CC-Switch logs. Merge alternate-model transcripts with their Codex session by session ID and timestamp; never count a CC-Switch request log as a separate session or as completion evidence.

Treat the current conversation as one of the sessions, not as the sole source. Record the number of source sessions and exact date range in the private ledger; display them when the report format calls for them. Merge duplicated transcript history from resumed or forked conversations while preserving each branch's unique tail. Retain separate sessions that merely cover the same project.

When a report includes Cursor records, identify the source (`Cursor local` or the SSH host), the transcript path, and the project/worktree when available. Treat Cursor compaction summaries as historical evidence from the same root task, merge them with the root transcript when their copied prefix matches, and do not count a compaction segment as an independent work item.

## Identify evidence sources

For each reported work item, retain its actual evidence source: `Codex·本地`, `Codex·<IP 或主机>`, `Cursor·本地`, `Cursor·<IP 或主机>`, `Claude Code·本地`, `Claude Code·<IP 或主机>`, or `飞书·<群聊或文档>`. A source label is an evidence annotation, not a replacement for the original detailed work narrative. In a standalone evidence report, include the applicable source beside each independent item or workload-bearing subitem. In an existing formal weekly report whose requested reference format has no source paragraphs, retain the complete item-level tool/location/model mapping in the private ledger instead of adding repeated source paragraphs. Explicit requests for visible attribution override this presentation choice. Retain session IDs and transcript paths in the private ledger or source note.

For AI-assisted work, append the verified model to each displayed tool/location label (or its private ledger entry in template-matching mode), for example `来源：Codex·本地（DeepSeek V4 Flash / deepseek-v4-flash）；目标：10.136.29.157`. Codex/Cursor/Claude Code identifies the client, not the model provider. Do not collapse DeepSeek, Kimi, or other verified models into a bare `Codex·本地` label or mention them only in the final source note. Use the recorded model identifier when no reliable display name is available; if model metadata is unavailable, write `模型未核实` rather than infer GPT from the client name.

Attribute the model at the work-item/turn level: associate the implementation and outcome with the applicable turn metadata, not every model ever observed in the session. For mixed-model themes, label each workload-bearing subitem separately; when several models actually contributed to one item, retain their verified contributions without counting the work twice. Keep implementation, independent review, and later deployment/verification attribution distinct. Session-wide model lists and CC-Switch routing logs are discovery aids, not proof that a model completed every task in that session. Inspect the original transcript when the collector digest does not establish this mapping.

Distinguish transcript location from execution/deployment target. For example, a local Cursor transcript deploying to 10.136.29.157 is `来源：Cursor·本地；目标：10.136.29.157`; an IP mentioned in local text does not prove the transcript came from that server. When duplicate evidence is read from multiple confirmed locations, preserve those source labels and merge the work once. Resolve SSH aliases to the actual host where available.

Read every date-matching Cursor turn, not only the transcript tail. Associate assistant outcomes with the preceding dated user turn. File modification time and compaction creation time are discovery hints, not proof that all historical work happened in the report period; verify claims against original turns and disclose undated or inaccessible evidence. Compaction segments belong to their root session, while unique branch evidence must be preserved.

## Build a session coverage ledger

Before drafting, build a private coverage ledger with one row per unique session or resumed/forked root thread in scope. Record the source, session ID, date range, title, user requests, work object, completion evidence, status, and report disposition. Within each row, retain the work-item-to-model mapping and supporting turn timestamps; distinguish an observed model ID from a separately verified routing provider.

- Inspect all user messages and all assistant final answers. Also inspect commentary or progress messages containing completed actions, fixes, deployment results, test results, or changed decisions; final outcomes alone are not sufficient.
- Inspect each large session in date order and extract its per-turn outcomes before clustering themes.
- Inspect remote SSH sessions and mirrored/forked transcripts as separate evidence sources, then merge copied prefixes while preserving unique tails.
- Treat analyses, diagnoses, scripts, documentation updates, deployments, and operational fixes as work items when they produced a decision, unblocked delivery, or changed the verified state.
- Include small completed items under the relevant parent theme with `已修复：`, `已处理：`, or `已补齐：` lists. Do not let thematic compression hide distinct completed problems.
- Record a specific exclusion reason for every non-trivial session that does not produce a report item, such as greeting only, request without evidence, duplicate transcript, unrelated personal support, or inaccessible source.
- Do not finalize the report while any non-trivial session has no disposition. Reconcile the ledger against the report and source note before drafting.
- Before finalizing, reconcile every included work item's verified model with its source label in the body or, in template-matching mode, the private ledger. A source note saying “含 DeepSeek/Kimi” does not satisfy item-level attribution. When correcting an earlier report, update the affected item labels and ledger while preserving the detailed work narrative, status, and unrelated themes; do not reassign a whole theme merely because one follow-up used a different model.

The coverage ledger is an internal audit artifact; do not paste it into the report unless the user asks for it.

## Establish evidence and status

Classify each item before writing:

- **Completed:** the user explicitly described it as completed, or a later final outcome records implementation and verification.
- **In progress:** the history shows work started but no completion evidence.
- **Requested only:** the user asked for it, but no later outcome confirms completion. Do not present it as an achievement.
- **Supporting work:** deployment, networking, containers, SSH, remote desktop, or tooling. Include it only when it materially enabled project delivery; otherwise omit it or place it in a short supporting-work item.

Include concise coordination work when Feishu or project records show that the user clarified requirements, aligned UI/process definitions, collected field feedback, coordinated issue ownership, or confirmed acceptance criteria. Treat this as a supporting-work item unless there is evidence of a separate delivered result. Do not omit it merely because it has no commit or test count. Keep it brief and distinguish alignment from implementation.

For Feishu chat attribution, count work toward the user only when the records identify the user as the speaker, initiator, assignee, or explicit follow-up owner. Do not count messages written by other participants merely because they concern the user's project, and do not infer ownership from group membership, being mentioned, or being present in a meeting. If ownership is unclear, list it as team context or exclude it from the user's work summary.

For this account, verify the Feishu user identity before attributing chat work; the current identity is `Flow`. Do not attribute messages from `Catalina` or other participants to Flow. When summarizing a Feishu daily-report document, treat it as a mixed project log unless each item can be matched to Flow's own messages or explicit follow-up. For standalone evidence summaries, a separate `飞书工作总结` may precede per-chat detail. Do not add it to an existing weekly-report template that has no such section.

Write the report in an impersonal, action-first project voice. Do not use any first-person pronoun. Start with the work object or an action verb, for example “完成……”“修复……”“验证……”“推进……”. Do not refer to the user as “Flow” in the main report. Keep third-person attribution only in the source note or when distinguishing another participant's work.

Prioritize plain-language readability over internal shorthand. Convert abstract management or engineering labels into the concrete symptom, affected workflow or user, action, and result. Do not use an abstract label as a substitute for explaining what happened. For example, write “标注审计查询变慢，原因是缺少索引，每张图都会触发全表扫描” instead of leaving it as a performance label; write “已提交但未质检的标注框没有计入工作量，现已纳入统计并上线” instead of a statistics-method label. Explain unavoidable technical terms once in the same sentence.

Prefer the latest confirmed state when the same feature was revised repeatedly, but do not drop independent fixes merely because they belong to the same theme. Consolidate the narrative and preserve distinct completed problems in labeled sublists. Preserve meaningful numerical evidence such as dataset counts, test results, version identifiers, and deployment ports only when present in the history.

Do not use an earlier generated work report as independent completion evidence. Trace its claims back to the original user-reported work or implementation outcome in the source sessions.

Do not expose credentials, tokens, cookies, private keys, or irrelevant personal information. History discovery remains read-only. Do not modify project code or services to produce a report. When the user authorizes writing the report to a document, use the applicable document skill to update only the requested range and verify it afterward; skill maintenance follows the standing synchronization rule above.

## Write the report

Read [references/report-style.md](references/report-style.md) before drafting. Unless the user requests another format, produce Chinese copy that is ready to paste into a status report. Maintain complete evidence coverage in the private ledger, but select and group the deliverable according to the user's requested scope, emphasis, and length. Do not restore explicitly excluded topics in later revisions.

For each main item, consider these four questions as drafting checks; do not expand them into mandatory sections:

1. What was done.
2. Why it matters.
3. What made it difficult.
4. How it was handled and what result was verified.

Draft around **work item → progress/status and key result → method and supporting evidence**. Fold significance or difficulty into a short background sentence only when useful. Do not mechanically expand all four points into separate paragraphs. Avoid leading with a release number, commit hash, or raw test count.

When the history contains several independent fixes or improvements under one feature, add a list after the main paragraph instead of packing them into a semicolon-separated sentence. Use `已完成：`, `已修复：`, or `已补齐：` only when they fit the reference format. When prior reports place bullets directly below the background paragraph, preserve that structure.

Every list item must be one complete sentence, not a noun phrase or terse label. State the action, the object or problem, and the result or verification. The `已完成：` list is curated rather than exhaustive: keep the important workload-bearing items, omit routine fixes and status updates from leadership reports. Bold the main technical object or verified outcome inside each `已完成` item.

```markdown
已完成：

- 完成 **2D 建图一键联合流程重构**，将连接、启动、停止保存和上传合并为并发流程，减少现场重复操作。
- 完成 **服务器定位建图从容器接口确认到真机出图的完整验证**，3D 和 2D 作业均产出可固化地图包。
- 完成 **标注工作量漏算修复**，将未质检但已提交的标注框计入工作量并部署到生产环境。

已修复：

- 修复 SSH 输出撑宽页面的问题，通过限制网格和子元素最小宽度避免移动端横向溢出。
- 修复压缩 MCAP 魔数常量错误，避免有效压缩包被误判为无效文件。
```

Only list work supported by the source sessions. Combine closely related fixes on one sentence when that improves readability, and do not turn every command, test case, or intermediate attempt into a separate item. Avoid generic agent narration such as “完成了相关工作”“进行了全面排查” unless the sentence states the concrete problem, action, and result.

Use restrained inline bold emphasis inside the main prose to surface the key problem, the key action, and the verified result, for example: **数采预检早于定位启动** and **数采文件和地图包下载接口均验证成功**. Do not bold long paragraphs, every technical term, or every sentence; the leadership template may use bold for one short progress paragraph. Match the destination's heading emphasis; bold the complete numbered title when prior reports do so. When used, keep the labels `已完成：`, `已修复：`, and `已补齐：` plain, with selective bold emphasis inside the following list items. Group independent technical problems into a concise list matching the reference rather than forcing extra labels.

Keep distinct technical themes separate, but combine small follow-up fixes under their parent feature. Distinguish facts extracted from history from reasonable plans or recommendations. Never invent test findings, failure modes, metrics, or business impact.

For Feishu and other collaboration records, summarize the communication outcome in one or two sentences: what was aligned, which project decision or follow-up it enabled, and whether it remains open. Do not list routine chat messages individually.

Match the reference placement of open issues and plans: use concise `待解决：` paragraphs under the relevant themes when that is the existing style; do not add a redundant standalone next-step section. For a standalone report requesting Feishu coordination details, summarize the work object, coordination, confirmed decision, and follow-up, then identify source chats/documents. In a destination weekly report, integrate those outcomes into the applicable theme and retain provenance privately when the template calls for it. Include session counts, duplicate counts, and access limitations in the evidence ledger; show them in the deliverable only when requested or appropriate to its format.

## Invocation examples

- `$report 本周`
- `$report 最近三天，按照为什么重要、难点、怎么做来写`
- `$report 2026-08-01 到 2026-08-15，精简版`
- `$report 汇总最近一个月的工作，并区分已完成和进行中`

Prefer `$report` for guaranteed explicit skill selection in Codex. Treat a plain user message such as `/report 本周` as an implicit trigger when it reaches the agent.
