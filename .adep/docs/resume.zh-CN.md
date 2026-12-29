# 跨会话恢复与异常处理

## 已有项目怎么继续

在新版解压后的 `adep/` 目录运行 `python install.py global`。原来用短入口则保留 `--compact`。若使用 `--keep-claude`，请手动合并 §8.3.1。重启 Claude Code，在**原工作树**打开新会话，说“继续上次任务，先核对进度”。普通用户无须逐条执行下列内部命令。

首次从 beta.2 升级时已有 `state.json` 和交接照常读取。此前没有记录的信息不能凭空找回。首次核对后 Leader 可主动运行 `state checkpoint`。换电脑或重新克隆时，只能依靠已同步的正式交接和代码，不能假设本地检查点也存在。

## 何时保存

| 触发点 | 实际行为 |
| --- | --- |
| state update、task、design、note、reopen、reset 及显式恢复 | 锁内先保存主状态，再原子替换本地滚动检查点。失败的状态校验不会写入两者 |
| TaskCompleted | 重读已登记的任务并检查证据，通过后刷新检查点。不会替 Leader 写 accepted |
| PreCompact | 已登记的非空闲任务先保存摘要和状态，再按原规则核对交接。手动压缩失败时阻断，自动压缩失败时报告缺口 |
| SessionStart | 读取当前状态、笔记和交接摘录。展示至多 8 个待核实子任务，提示分支或 HEAD 变化。不启动代理，不执行交接命令 |
| state sync | Leader 核实后显式同步已登记笔记到 HANDOFF 的受管区。人工改动冲突会停止，不改 TODO、不自动提交 |

检查点位于 `.adep/runtime/checkpoint.json`，每工作树一份，包含完整状态副本、Git 基线、时间、触发来源、短摘要和校验值。按当前状态大小写入，只有一份滚动副本。新写入的前一份有效状态在 `.adep/runtime/state.backup.json`，本地摘要在同目录 state-revision.json。新备份恢复前核对工作树和内容摘要，拒绝混用其他目录的材料。首次升级且无新版恢复文件时仍可读取 Git 元数据中的旧备份，不会删除旧副本。主状态和检查点分别原子替换，中途进程退出可能只写成第一份。两者不一致时先核对有效主状态和真实 Git 差异。检查点校验值用于发现意外损坏，不提供身份认证。不要在笔记和状态中存放密钥。

## Leader 常用操作

以下是 Git Bash 示例。在 PowerShell 中可用 `$ADEP = Join-Path $HOME ".claude/hooks/adep/adep.py"`，自定义配置目录按实际位置修改。JSON 参数也可以通过 UTF-8 标准输入传递。

```bash
ADEP="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/adep.py"
python "$ADEP" state brief
python "$ADEP" state show --summary
git status --short
git diff --stat
git diff --cached --stat
git worktree list --porcelain
```

确认原任务的阶段和改动后，按原流程登记真实状态。笔记示例只表示参数格式，按实际事实填写。

```bash
python "$ADEP" state note --json '{"next":"核对上传接口重试用例","risk":"旧实例停写状态尚待确认"}'
python "$ADEP" state note --json '{"decision":"沿用现有联合唯一约束","evidence":"见 .adep/evidence/retry.md"}'
# 确实已解除该风险后才清除对应字段
python "$ADEP" state note --json '{"risk":null}'
# 核实笔记可以随项目共享后同步
python "$ADEP" state sync
git diff -- .adep/HANDOFF.md
```

四个字段均为单行，最多各 400 字。只更新传入字段，null 用于移除。受管区用 ADEP-NOTES 注释标记，单独校验，重复同步不增加重复段落。若冲突，保留人工修改并人工核对合并。每次切换任务先核实旧交接及已归档内容。自动保存只发生在本地，压缩事件不会擅自改写受 Git 跟踪的文件。正式交付仍需核对正文、验证证据和推送快照。

## 中断后怎么决定下一步

- **任务还在 active**。先查原调用的实际 ID 和运行状态，检查工作树中的未提交成果。确认原写入者停写、可安全移交后再重派。进程状态未知时，暂缓冲突部分。正在运行的 Agent 和聊天记录不在检查点里。
- **任务已 ready_for_review**。先核实实际结果，优先复验已有成果。审批和验收都不能从历史摘要推断。
- **HEAD 或分支已变化**。核实是否仍为同一任务，检查未提交、未跟踪和暂存改动，重验受影响结果。匹配后运行 `python "$ADEP" state checkpoint` 显式更新基线。自动压缩不替你确认新基线。相同 HEAD 不证明工作区无变化。
- **主状态损坏或缺失**。先执行 `state brief`，此时即使展示候选也返回非零。核实来源、时间、分支、版本与交接后，方可执行 `python "$ADEP" state recover --checkpoint --confirm`。有效主状态不能被覆盖。校验不符、跨工作树或基线不符时拒绝恢复。恢复后状态为 blocked，旧设计和整体验收作废，原 accepted 项退回待复核。按实际根因回退，L2/L3 重新登记设计。
- **检查点损坏**。不要覆盖原件。保留并在明确归属后隔离损坏文件，核实有效主状态后再执行 `state checkpoint`。主状态也损坏时按原 `state recover --confirm` 读取上一份有效备份，或按 [安装指南](installation.zh-CN.md) 明确重建。不要把运行目录当成永久备份。

## Windows 换行

`stamp` 和 `state sync` 按 UTF-8 字节写入，已有 BOM 及 LF、CRLF 格式保留。快照绑定会修正旧文本模式造成的重复回车。受管区按规范化换行核对摘要，避免 Git 替换换行后将其误判为人工修改。已有正文须通过交接校验。混合换行文件以已有正文为准，新增内容在存在 CRLF 时采用 CRLF。

## v1.9.0-beta.1 接管与排障

先用 `python install.py doctor 项目目录` 查看全局及项目 settings 中每类 ADEP 命令数量，核对角色、原生 Hook、状态与检查点。该命令不执行配置中的外部命令。插件、托管策略或其他来源的 Stop 仍需在客户端用 `/hooks` 核对。

以下为已初始化项目的 Bash 示例。将 ID 换成 SessionStart 提供的当前会话标识。不要把会话 ID、临时文件和配置目录写入共享交接。

```bash
ADEP="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/adep.py"
python "$ADEP" state brief
python "$ADEP" state show --summary
git status --short
python "$ADEP" state claim --session ID
```

已有其他 Leader 时先查证旧进程已停写，禁止仅依超时强行接管。确认后运行 `python "$ADEP" state claim --session NEW --takeover --previous HASH --reason "已核实原进程退出，工作树差异已复查"`。HASH 是当前 leader 字段的完整值。此后每条写命令都带新 ID。认领约束 ADEP 的状态写入，不能锁住编辑器或其他直接修改源码的进程。缺少客户端标识时，未认领的旧任务仍支持原有 CLI。

重派时用当前 attempt 更新 owner、agent_id、scope 和 active，用 memory tasks 任务ID 查看新编号。例如当前编号为 "2" 时，单独验收用 `state task t --session ID --json '{"attempt":"2","status":"accepted"}'`。先核实对方在相同编号下提交的 ready_for_review 及其证据。编号用于拒绝过期回报，不提供身份认证。

state show 中 metrics 统计各阶段墙钟秒数、claim、task 写入与 reopen 次数，包含等待时间。超过两小时未登记进度会提示复核。恢复和回退的证据处理从严，返工会重开全部已验收及待验收子任务。验收摘要涵盖 Git 索引及未忽略的工作树源码，也检查迁入 .adep/docs/ 的文档，其他 .adep/ 内容按原有交接规则另查。Git 忽略项、外部服务、运行环境变化须另行核实。旧版已完成任务缺少摘要，不允许直接充当新版 S9 验收。独立新任务按原规则核对后 reset，同一任务返工用 reopen。
