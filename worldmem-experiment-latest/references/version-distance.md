# 计算分支提交差距

比较的是**构建实际来源提交 A**与**本次从目标远端获取的分支最新提交 T**，不是本地 checkout 的 HEAD 与某个同名目录。先验证构建来源，再计算；保留完整 SHA，展示可缩写。

在已确认的同一仓库内，获取目标远端分支后将它解析为不可变完整 SHA。命令参数来自已核验值并正确引用：

```bash
git rev-parse --verify "${actual_sha}^{commit}"
git rev-parse --verify "${target_sha}^{commit}"
git rev-parse --is-shallow-repository
git merge-base "$actual_sha" "$target_sha"
git rev-list --left-right --count "$actual_sha...$target_sha"
```

最后一条的**左列为 ahead（A 独有提交），右列为 behind（T 独有提交）**；输出版本表时落后数在前，不能抄反。不加 `--first-parent` 或 `--cherry-pick`，默认统计可达的全部提交，包括合并提交；不同补丁等价性分析另行说明。

| ahead | behind | 解释 |
|---:|---:|---|
| 0 | 0 | 两个 SHA 相同才判源码基底相同；再检查产物和额外补丁 |
| 0 | N > 0 | 旧版是目标的祖先，落后 N 个提交 |
| N > 0 | 0 | 本次构建含目标分支之外的提交，不等于目标分支原样最新 |
| M > 0 | N > 0 | 已分叉：领先 M、落后 N，不能只报落后数 |

浅克隆可能截断祖先和提交数。应在允许读取的范围内补全相关历史，再核验计算；无法补全则报未知。缺少 commit 对象、fetch 失败、无共同祖先、来源仓库不同或构建混合替换且无法证明基底时，也报未知并说明原因，不填 0。无法比较的来源不能依赖 `rev-list` 的一个数字判定落后。

如需解释差异，查看 `git log --oneline "$actual_sha..$target_sha"`，只展示与任务相关的提交摘要；不要把示例或历史核查的数量用作当前结果。
