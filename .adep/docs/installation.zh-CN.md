# ADEP v1.9.0-beta.4 — 安装与使用

本包面向 Claude Code + Git。保留上一版 Leader 强制委派与 S0–S9 工作流，并修正所有 Push 前无例外交接的要求。使用 Python 3.10+ 标准库与 Git，无 pip 依赖。Windows 需要 Git for Windows / Git Bash；Linux、macOS 使用 shell。推荐 Claude Code ≥ 2.1.295（`onFailure: block` 支持版本）。实际安装前执行 `claude --version`、`git --version`、`python --version`。本包没有在真实 Claude Code 或 Windows 客户端运行，测试仅覆盖 Python/Git 及模拟事件。

## beta.4 升级与项目边界

1. 在新目录解压并从中安装。一般使用 `python install.py global --compact`，保留完整入口可继续用 `python install.py global`。两者都替换全局 CLAUDE.md。自定义入口使用 `--keep-claude` 手工合并。升级后重启，避免旧进程与新进程同时写同一工作树。
2. 全局升级不重置项目，不扫描或搬动业务目录。首次正式开发按 S0 检查原项目，再用安装目录的 `adep.py memory init` 补齐知识入口。新仓库初始化创建 `.adep/docs/`，后续也可由 memory init 补齐。无需向各项目复制整套发布手册。若项目的忽略规则匹配所有 docs 目录，请先用 `git check-ignore -v --no-index .adep/docs/说明.md` 核对，按项目约定解决。
3. 运行 `python install.py doctor 项目路径` 核查安装。已安装的旧项目无需重置活动任务。见[渐进式读取](memory.zh-CN.md)及[续接](resume.zh-CN.md)。保留旧恢复材料，勿执行会清空忽略文件的清理操作。不要复制其他工作树的 runtime。
4. 发布源码的 `docs/` 已迁入 `.adep/docs/`，验证报告亦在其中。若管理 ADEP 源码本身，请按版本差异合并旧路径，先确认本地增补。业务项目已有同名目录不在迁移范围内。

### v1.8.0-beta.4 模式入口

使用新版目录的安装器升级。默认安装完整规则，使用短入口时继续加 `--compact`。使用 `--keep-claude` 时还需合并新版开头的模式规则和 §5.1。重启，确认 `/hooks` 中出现 UserPromptSubmit，另有原有八类事件。按[开发模式说明](modes.zh-CN.md)做一次隔离测试。下文的常规初始化、阶段和状态登记针对 FULL。推送交接门禁适用所有模式。

## v1.9.0-beta.3 跨语言复杂度审查

函数、类型、文件、参数、嵌套及两类复杂度仅供参考。新增可选的度量解释命令，不增加运行时拦截。参见[审查指南](quality.zh-CN.md)。

## v1.9.0-beta.2 分层知识与归档

首次 FULL 开发在已初始化项目执行 `memory init`。使用 `state show --summary`、`memory tasks` 和 `memory context --module parser --role backend` 分页接手。结项后 reset 自动保留交接原文和本地状态，仅轮换明确标记区。检查点读写统一规范化工作树路径。详见[知识与归档手册](memory.zh-CN.md)。

## v1.9.0-beta.1 升级

本版支持会话级模式、只读问答、进度检查点、会话认领、过期回报拦截和验收快照。详见[会话与验收](modes.zh-CN.md)。

**全局安装直接覆盖受管文件，成功后清理可识别的旧安装备份。** 先用 `python install.py backups --preview` 查看清单。自定义全局规则请用 `--keep-claude` 并手动合并。项目状态和恢复副本保留。在已初始化的项目运行 `python install.py doctor 项目路径` 排查重复入口。

安装器仅在写入期间保留旧内容的内存副本。普通写入失败时尝试逐项回滚，断电或强制终止没有整批恢复保证。`--keep-claude` 会跳过全局 CLAUDE.md 及其历史副本。清理只匹配受管路径下有效的 `原文件名.adep-backup-YYYYMMDD-HHMMSS-ffffff`。

- 仅检查用户配置根目录、hooks/adep、其 templates 与 agents、用户级 agents 中对应的受管文件。不同位置的同名文件分开计数。跳过非标准命名、无效日期、符号链接及缺失原文件的组。项目交接、检查点、Git 内的状态恢复备份与损坏原件不在清理范围内。
- 如需永久保留某份历史自定义配置，请在升级前移出这些目录，或改为其他命名。与安装器格式完全相同的手工副本无法区分。不要并发运行多个安装器。文件被占用或权限不足时保留文件并提示，解除问题后再执行升级即可重试。

### beta.3 升级提示

在新版目录运行原安装命令，短入口用户继续加 `--compact`。重启后原活动任务可续接，首次检查点由下一次状态更新、压缩或显式保存生成。升级不会重置项目。详见[跨会话恢复与异常处理](resume.zh-CN.md)。下文 beta.2 命令仍适用。

## 1. 安装

解压后，在解压目录执行一次（Windows 可用 `python` 或 `py -3`，Linux/macOS 可用 `python3`）：

```bash
python install.py global
```

该命令安装全局 CLAUDE.md、合并九类 Hook 配置，并将校验脚本、项目初始化工具和模板一并部署到 `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/`。默认以本包协议替换全局 CLAUDE.md，请将原规则中仍需保留的自定义内容合并回来。如需保留原规则自行合并，运行 `python install.py global --keep-claude`。其他 Hook、模型及权限配置保留。不执行 commit 或 push。

### 从 beta.1 升级或切换入口

在新版解压目录中选择其中一种安装方式，完成后重启 Claude Code。自定义规则较多时优先保留并手工合并。请在安装前停下并行的安装或配置修改。

| 命令 | 全局 CLAUDE.md | 适用情况 |
| --- | --- | --- |
| `python install.py global` | 默认安装完整原文，也用于从短入口切回 | 需要启动时具有完整规则，或工具无法按路径读取 |
| `python install.py global --compact` | 写入任务分流、必要约束及自动生成的完整章节行号索引 | 希望按阶段取用协议，具备读取安装路径的能力 |
| `python install.py global --keep-claude` | 保留当前入口，手工合并 | 已维护独立规则，暂不替换全局文件 |

三者都部署完整 `hooks/adep/CLAUDE.md`、校验器、模板与 54 个角色。短入口和保留入口互斥。短入口只减少入口文本，不保证模型实际按需读取，也不能保证总用量降低。索引对应安装时的完整协议，升级短入口请继续显式带 `--compact`。手工改过该副本或移动了配置目录时，先核对路径与行号。`--keep-claude` 只保留全局入口，不会自动合并用户改写的受管角色。

安装器检查关键源文件、角色冲突及目标路径，在内存中记录被修改的受管文件原文。相同配置不重复写入。单文件用原子替换，多文件安装中途发生磁盘或权限错误时请核对回滚结果。升级保留已有项目状态，不导入别的 worktree 的任务。若曾手工包装旧 ADEP 脚本，安装器会保留无法明确识别的自定义命令，升级后请在 `/hooks` 核对有无重复执行。

`python install.py agents --check` 核对分发和用户级角色文件。`/agents` 与 `/hooks` 用于核对实际客户端。完整工程情景见[手工验收示例](scenarios.zh-CN.md)。

**以后不需要用户逐项目安装。** Leader 收到正式开发需求，在 S0 识别 Git 工作树后自主运行全局工具（以下是 AI 执行的命令，不是用户的重复安装步骤）：

```bash
python "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/install.py" repo . --check
# 缺失时由 Leader 在权限范围内执行：
python "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/install.py" repo . --init
python "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/install.py" repo . --check
```

Python 3.10+；PowerShell 使用实际配置目录的绝对路径。命令可从项目子目录执行。只读问答及非 Git 项目不创建文件；SessionStart 只提示，不自动写入。所有正式 Git 开发（包括 L1）初始化缺失的 .adep/TODO.md、.adep/HANDOFF.md、本地状态与原生 Hook；.adep/TODO-FIN.md 按需归档时创建。已有文件保留，模板须填入真实内容。Leader 将状态设为 active，登记真实 level（L1/L2/L3），维护真实阶段；L2/L3 在 S3 通过设计记录门禁再进入 S4。`--check` 仅验证初始化结构，不代替验收。已有第三方 Hook、自定义 hooksPath 或权限冲突时不得覆盖，须安全处理；状态已被跟踪时须先解决。Git worktree 共享原生 Hook，各自初始化独立状态。初始化不授予提交和推送权限。

重启 Claude Code，输入 `/hooks` 确认 9 个事件均已加载。普通 Bash 命令应正常执行；如果 Python/脚本/Hook 崩溃，PreToolUse 的 `onFailure: block` 会阻止 Bash/PowerShell（不仅是 Push），请修复安装，不要关闭门禁继续推送。独立检查脚本：`python -m unittest discover -s tests -v`（在解压目录执行）。

### 手动安装或合并

推荐使用全局安装器；手动安装还须部署 `install.py`、`settings.json`、`CLAUDE.md`、`templates/`（含 `compact.md`）和 `agents/` 分发副本到全局 `hooks/adep/`，并安装全局 CLAUDE.md 与用户级 `agents/`（不得覆盖其他同名角色）。将 `hooks/adep_*.py` 全部复制到全局 hooks/adep/，并将 `hooks/adep.py` 复制至 `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/adep.py`，将包内 `settings.json` 的各事件合并到现有配置，不要覆盖其他设置。然后由 Leader 在 S0 按 `repo --init` 安装原生 Hook。已有 `core.hooksPath` 或第三方 `pre-push` 时安装脚本拒绝覆盖；需由仓库负责人手动串联：在有效 `pre-push` 中先将标准输入原样保存到临时文件，再分别以该文件作为 stdin 调用已有检查器和 `python /绝对路径/adep.py git-pre-push "$@"`，任意非零即退出，最后清理临时文件。确保有效 Hook 内含 `ADEP_NATIVE_HOOK` 标记，保留原有逻辑并设置执行权限；不要仅添加标记而不实际调用脚本。不要使用共享 hooksPath 时不加审查地安装到所有仓库。

## 2. 九种 Claude Code Hook 和一个 Git Hook

| 事件 | 行为 | 作用范围 |
|---|---|---|
| UserPromptSubmit | 识别明确的单次模式指令，普通输入恢复 FULL | 同一会话和工作树 |
| SessionStart | 提示初始化；注入 TODO、HANDOFF 各最多 3500 字符及当前阶段提示 | 所有 Git 工作树；只读提示 |
| PreToolUse | 识别 Bash/PowerShell 常见直接推送，检查原生 Hook、已提交交接和 HEAD 快照；拒绝复合推送和显式跳过 Hook | 全局；未安装原生 Hook 的仓库也拒绝识别到的推送 |
| PreCompact | 手动压缩前检查交接结构；自动压缩保留恢复指令及缺失提示 | 活动状态项目；自动压缩不强拦截以免无法恢复 |
| TaskCompleted | 检查真实任务 ID 是否登记、结果、范围、验证及剩余事项 | 活动状态项目；待验收可完成原生任务，但不等于 Leader 已验收 |
| SubagentStop | 检查已登记代理是否提交成果/证据；未登记只读代理不拦截 | 活动状态项目；继续回合保护避免无限循环 |
| Stop | 检查 Leader 是否到 S9、全部任务 accepted 及交接/验证/审查证据；待确认/阻塞可停 | 活动状态项目；继续回合保护不宣称完全强制 |
| PostToolUse | Edit/Write/MultiEdit 后检查可识别文件的 Git diff --check，提醒阶段越界 | 活动状态项目；仅提醒，不回滚或声称撤销已完成的编辑 |
| TeammateIdle | 检查已登记团队成员任务；真实阻塞有说明时允许空闲 | 活动状态项目；团队功能启用才可能触发 |
| Git pre-push | 逐条读取实际本地/远程引用与对象 ID，验证提交内交接、快照及两份文档更新 | 已安装原生 Hook 的仓库，适用于人和 AI 的常规 Git 推送 |

## 3. 每次 Push 的实际流程（无任务级别豁免）

1. 更新真实 .adep/TODO.md 与 .adep/HANDOFF.md，使用模板固定二级标题（不可保留待填写、待补充等占位内容）。Leader 审查真实文件路径、命令、结果、状态、权限及下一步；模板和脚本无法判断这些语义是否真实。
2. 明确用户授权、查看 Git 差异，暂存本次应提交的代码与 .adep/TODO.md，不包含无关用户变更。
3. 执行 `stamp`，将暂存区所有跟踪文件（包括 .adep/TODO.md，但不含 .adep/HANDOFF.md 自身）的 Git 树条目绑定为 SHA256。任何后续暂存区变更都可能使指纹失效；必须重新绑定，避免新代码未交接。只在已暂存快照上绑定，不自动暂存、不提交。
4. 暂存 .adep/HANDOFF.md；查看暂存区差异，确认授权后提交，再检查已提交版本。
5. 单独执行已授权的 `git push`，核实远程结果。

```bash
# 示例：在项目根目录执行，具体业务文件请换为实际已授权路径
 git status --short
 git add path/to/changed-file .adep/TODO.md
 python "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/adep.py" stamp
 git add .adep/HANDOFF.md
 git diff --cached --stat
 git diff --cached
 # 确认授权后执行
 git commit -m "feat: 实现功能并同步交接"
 python "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/adep.py" check
 git push
```

PowerShell 用 `$env:CLAUDE_CONFIG_DIR` 或 `$HOME/.claude/hooks/adep/adep.py` 的实际路径，不要直接使用 Bash 参数展开语法。`check` 仅检查 HEAD 已提交快照，实际推送仍由原生 Hook 检查。已有远程分支必须相对真实远程旧提交更新两份交接；远程旧对象本地缺失时先 fetch。首次推送按最新提交及其父节点检查两份文档是否更新，因此从旧分支直接创建远程分支也可能需要专门提交一次新的交接。无引用更新的 no-op push 检查 HEAD 快照，但无需无意义地创建提交。非 HEAD 分支可由原生 Hook 直接校验；Claude 预检额外要求当前 HEAD 也具备有效交接（保守设计，必要时切换实际待推送分支）。默认不支持标签、删除引用、镜像推送；这类操作需要另外设计并获授权，不应关闭 Hook 来处理。

### beta.2 交接兼容检查

- 两份交接仍使用原固定标题。每个必需二级标题只出现一次。`任务状态` 节含真实勾选项，`立即执行步骤` 节含闭合的 Markdown 命令块，至少一行非空、非纯 # 或 // 注释。旧文档如把命令放在别处，把可执行的下一步放回对应章节即可。不执行交接里的命令。SHA256 行不能代替章节内容。
- `repo --check` 同时检查两份交接的忽略配置，包括已跟踪文件。`stamp` 要求索引中存在最新普通 TODO 文件。项目检查、快照与实际提交树检查拒绝本地 `.adep/state.json`、`.adep/.state.json-*.tmp`、`.adep/tmp/` 与 `.adep/runtime/`。遇到跟踪冲突先核查并保留原件，未经授权不得清理用户索引或改写历史。校验对象为指定快照，未逐一审计历史祖先提交。
- 旧项目的本地 `pre-push` 若指向已移除的 Python 或全局脚本，先由负责人核实路径和其他检查器再修复。文件标记与执行位只是一部分证据，仍须真实推送验证。

## 4. Leader 状态与任务证据

`.adep/state.json` 是每个工作树的本地辅助状态，不进入 Git，也不替代跨会话 TODO/HANDOFF。初始化为 `idle`，只读问答可以保持 idle。正式任务开始时由 Leader 写入 `active` 与真实阶段；结束前用 `completed`/`S9`，等用户确认或遇到真实阻塞时用 `awaiting_confirmation`/`blocked` 并填写 reason。恢复会话时依据仓库文档核对状态。禁止为了放行而提前设置完成或 idle。

示例（仅示意字段，不得把示例当成实际证据）：

```json
{
  "status": "active",
  "stage": "S6",
  "reason": "",
  "validation": "",
  "review": "",
  "handoff": "",
  "tasks": {
    "1": {
      "owner": "backend-implementer",
      "agent_id": "实际运行时返回的代理ID",
      "scope": "app/api/upload.py, tests/test_upload.py",
      "status": "active",
      "result": "",
      "validation": "",
      "remaining": "尚未执行验证"
    }
  }
}
```

- 任务键应使用 Claude Task 工具的真实任务 ID；`owner` 用真实 teammate_name 或可唯一关联的 agent_type，已知 agent_id 时优先记录实际 ID。不要虚构标识。普通子 Agent 不一定关联 Task 工具，请使用真实代理身份登记；如果未登记，退出检查不会自动把它识别为该任务。
- 实现者先提供实际成果、路径、验证命令与结果、剩余事项；Leader 汇总为 `ready_for_review`，核对 diff 和实际证据后改 `accepted`。`TaskCompleted` 允许待验收成果进入原生任务完成状态，但 ADEP 最终 Stop 仍要求 accepted；真实阻塞使用任务 status `blocked` 与 remaining 中的原因/解阻条件，不能作为已验收。
- S9 的 validation、review、handoff 填真实命令/结果、审查结论、交接位置；不要填占位符或假证据。状态字段的内容检查不是自动执行测试。不得从状态或文档提取任意命令自动执行。
- 同一工作树默认只有一个 Leader 管理状态，避免多个会话复用相同任务 ID 或并发写状态。并行 Agent 在各自文件边界工作，Leader 串行汇总；独立 worktree 的状态不自动同步，需在其工作树登记相关任务，或由 Leader 在主工作树验证真实结果。
- `Stop`/`SubagentStop` 遇到 stop_hook_active 时允许结束回合以避免死循环；这不是验收通过。`TeammateIdle` 若任务无法继续应显式记录真实 blocked 原因。事件缺失、用户中断、平台错误时不保证运行这些门禁。

### beta.2 任务交接与返工

Leader 先执行 `state show`。进行中工作按现有事实续接，禁止改回 idle。等用户确认或遇阻时，切换状态须填写实际原因。解阻后先恢复 active。上次已完成且确为新任务，核对归档及交接再执行 `state reset --confirm`。同一已结项任务发现缺陷则使用 `state reopen`，不清空任务清单。

下例仅说明参数。实际任务 ID、范围、身份和证据均取自本次运行。受管状态由 Leader 更新。以下各段在对应条件下单独使用。

```bash
ADEP="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/adep.py"
python "$ADEP" state show
# 已登记 owner / scope 的活动子任务提交真实证据
python "$ADEP" state task "$TASK_ID" --json '{"status":"ready_for_review","result":"补充超时重试场景","validation":"重放同一请求两次，数据库新增一条记录","remaining":"待核对整体联调"}'
# Leader 独立核对上述范围、证据和影响，再单独接收，禁止在接收时偷换成果
python "$ADEP" state task "$TASK_ID" --json '{"status":"accepted"}'
```

```bash
# 仅用于同一已结项任务返工。--stage 选择实际根因阶段 S0 至 S8
python "$ADEP" state reopen --stage S6 --reason "补查请求超时后的重复落库问题"
# 针对需返工的子任务重新提交，原有 owner 和 scope 可沿用
python "$ADEP" state task "$TASK_ID" --json '{"status":"active"}'
```

- 原任务仍在进行时用 `state update` 回退。阶段回退、级别变化、恢复、重新登记设计、返工和子任务证据变化会清除失效的整体验证、审查与交接结论。回退 S0–S3 重新设计。已处 S3 而证据失效时先回 S2 再进 S3。重开后保留清单，需由 Leader 识别受影响的条目并逐项退回，禁止复用失效的验收。
- 写入 `completed` 前要求 active 任务到 S9，适用设计、两份交接、三项整体结论与已验收子任务齐备。已有 completed 记录仍可修正有效交付字段。单写“OK”“通过”“已完成”等空结论会被拒绝。Stop 再做检查，原防停止循环逻辑保留。任务受阻仍允许如实报告有限交付，不能用状态冒充通过。
- 双方都有 agent_id 时优先按实例匹配。缺少 ID 的旧记录或只有队友名称的事件仍回退到名称，须保持可唯一定位，避免同名歧义。

### 4.1 v1.2 状态维护与故障恢复

升级仍只需运行 `python install.py global` 并重启 Claude Code。已有项目状态不自动重置，原生 Hook 指向同一个全局脚本，无需用户逐项目重装。Leader 下次 S0 的 repo --check 如发现旧版本缺少临时文件排除规则，应自主运行 repo --init 补齐。Leader 在工作树中执行以下命令（Git Bash 示例，PowerShell 使用实际绝对路径）：

```bash
ADEP="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/adep.py"
python "$ADEP" state show
python "$ADEP" state update --json '{"status":"active","stage":"S0","level":"L2"}'
python "$ADEP" state task 1 --json '{"owner":"worker","status":"active"}'
```

以上只是命令格式示例，任务 ID、执行者和阶段必须按真实情况填写。所有修改必须经过 CLI；同一工作树依旧只允许一个 Leader 管理状态。局部合并、进程锁和原子替换可防止 CLI 并发更新丢失或写出半截 JSON；旧工具或外部直接写文件仍可能损坏状态。`state reset --confirm` 只用于已结束或空闲任务。工作树进程锁仍在 Git 元数据的 `adep/`。前一份状态备份、摘要和损坏原件写入本地 `.adep/runtime/`，不得纳入 Git。

- 如果报 `Hook 输入（stdin）`，检查 Claude Code 的事件输入；若报 `.adep/state.json`，表示项目状态读取/解析或结构检查失败。诊断日志位于全局 `hooks/adep/diagnostics.jsonl`，仅记录时间、事件、异常类型、固定来源和解析位置，不记录原始输入、代码或凭据；达到约 2 MB 后停止追加，必要时由管理员归档。
- `PostToolUse` 遇到解析错误以 `additionalContext` 提示 Leader，返回 0 代表提醒型 Hook 正常结束，不代表检查通过，也不会回滚已执行的 Edit。`PreToolUse`、Git pre-push、任务验收仍保持原有严格门禁。
- 已损坏状态不得自动清空。先核对交接和实际代码。`python "$ADEP" state recover --confirm` 使用前一次有效备份，保留损坏原件并标为 blocked；如果 v1.1 从未生成备份，Leader 应根据 TODO/HANDOFF、Git 与真实任务构造完整状态 JSON（必须有真实 reason），以 `python "$ADEP" state repair --confirm --json '<完整JSON对象>'` 明确重建，保留原件并标为 blocked。恢复/重建之后仍要核实实际阶段及任务，不视为验收通过。
- 不要通过手工删除 `.adep/state.json`、关闭 Hook 或设置 idle 来消除报错。若安装目录或已有自定义配置有变化，重新运行安装器，并核查自己保留的自定义规则。

### 4.2 v1.3 设计决策门禁与工作区

请阅读 [分析与决策指南](decision.zh-CN.md)。新任务在 S0/S1 登记真实级别；L2/L3 在 S3 录入设计证据并通过 `state design-check` 后再推进 S4。已有 v1.2 活动状态不自动重置；重新设计时回退 S3，登记级别及实际证据。恢复/重建会清除可能失效的设计记录。已结束任务经核对后使用 `state reset --confirm` 开始新任务。CLI、原子写入与备份沿用现有安装，不需要重新初始化各项目。

L2 默认使用独立 Worktree，L3 在环境及权限允许时必须使用；各并行写入 Agent 隔离，Leader 负责实际工作区初始化、集成与清理。此策略由提示词约束，不新增强制 Edit Hook，以避免误拦截只读分析、文档准备及已有工具流程。

## 5. 约束边界与安全说明

- Git 原生 Hook 基于实际推送提交的内容与 SHA256，不受 upstream 缺失、显式目标分支影响；它不能证明交接中的文字和测试结果是真实的，也不证明代码满足业务需求。指纹可由有写权限的人重新生成，并非签名。
- Claude Hook 不是 shell 沙箱；复杂 Shell、别名、变量展开、间接脚本、MCP/其他 Git 客户端等不保证识别。原生 Hook 仍可被 `--no-verify`、hooksPath 改动或删除绕过。需要不可绕过的门禁时，用远程 pre-receive 或保护分支 + CI（CI 阻止合并不等于阻止推送）；本包未部署服务端门禁。
- PreToolUse 的匹配对复杂/带引号示例命令可能保守误拦截；将真实推送单独执行。PostToolUse 不是代码语义审查，不能覆盖所有通过 Bash 写文件的情况。生命周期状态必须由 Agent 正确维护；新任务的设计证据在 CLI 推进阶段及 Stop 时检查，但不证明事实、审查调用和论证真实，也不覆盖所有工具写入。没有独立的完整状态机禁止所有非法 S0–S9 跳转，也没有自动启动/派遣 Agent 的 Hook，强制委派由 CLAUDE.md 执行。
- Hook 读取本地交接，SessionStart 会把有限文档内容提供给模型。交接中禁止记录密钥、令牌、密码或不必要的隐私数据。脚本不上传文件、不联网、不调用第三方服务；Git push 本身按正常 Git 行为运行。

## 6. 卸载或回滚

按需恢复自行保存的旧配置，或只移除 ADEP 的各事件入口；避免覆盖后来新增的配置。重启 Claude Code。单仓库 Git 原生 Hook 只有确认文件为 ADEP 安装且无其他用户修改时，才可由仓库管理员移除；保留 TODO/HANDOFF 和项目历史。卸载是用户管理操作，不是允许开发 Agent 为通过门禁而执行的步骤。

## 7. 官方接口参考

- [Claude Code 上下文与规则文件](https://code.claude.com/docs/en/memory)
- [Claude Code 子 Agent 的上下文与协作](https://code.claude.com/docs/en/sub-agents)

- Claude Code Hooks reference: https://code.claude.com/docs/en/hooks （事件、输入、退出码、onFailure、matcher）
- Git githooks: https://git-scm.com/docs/githooks#_pre_push （实际推送引用输入）

测试详情见 [验证记录](TEST-RESULTS.md)。未在你的实际客户端安装；请先在测试仓库完成一次端到端推送验证，再用于正式项目。


## v1.6 完整团队升级

执行 `python install.py global` 并重启 Claude Code。安装器自动部署完整 54 角色；原有角色保留名称，升级直接替换受管定义。`python install.py agents --check` 校验文件完整性，`/agents` 核对真实客户端加载。无需逐个项目安装。完整职责、UI/UX 工作流与场景组合见[团队手册](team.zh-CN.md)。无浏览器、设备或设计工具时须明确未验证，不得将缺失能力当作已验收。

## 历史 v1.5 角色治理升级

全局命令不变：`python install.py global`。新增原生角色安装到配置目录 `agents/`，同时在 `hooks/adep/agents/` 保留分发副本以便自检/再次安装；不修改项目文件、不启用实验性 Agent Teams、不修改模型或权限设置。角色冲突（非 ADEP 管理的同名文件）在安装前拒绝；请先人工确认并改名或备份冲突定义后重试，不自动覆盖。已管理角色有变化则原子替换，重复安装不重复写入，不删除未知角色。

重启后 `/agents`、`/hooks` 检查实际加载；可用 `python install.py agents --check` 检查安装文件完整性（不是客户端加载证明）。使用 `--keep-claude` 时需要自行合并新版作用域和路由规则。回滚时退出客户端，恢复安装前的 CLAUDE.md/settings.json/脚本备份；只删除本版本新增且确认未改动的 ADEP 角色，不删除其他定义。详情见[角色指南](agents.zh-CN.md)。真实客户端及跨平台兼容性以实际测试为准。

## v1.4 架构治理升级

执行原有全局安装命令即可，安装器、Hooks、状态格式及已有项目初始化保持不变。Leader 按全局 CLAUDE.md 第 4.1 节在 S0/S2 识别并读取核心流程和扩展点，在 S5 按需建立或更新架构文档，在 S7/S8 验证真实启禁用与核心回归。无需用户手工创建架构文件；优先复用已有文档。见[核心流程与扩展点指南](core-flows.zh-CN.md)。新增规则不是独立的语义拦截器。

## v1.7 旧项目升级

全局安装后，在旧项目运行 `python "$HOME/.claude/hooks/adep/install.py" repo . --init`。旧版结构可识别的 TODO/HANDOFF 文档对迁移至 `.adep/`，冲突不覆盖。旧 TODO-FIN 无可靠归属标记，核实后手动移动。核对链接、暂存旧路径删除与新路径、重新 stamp 后提交。旧提交仍保留原路径，不能直接用新门禁推送未迁移的旧分支。运行目录使用 Git 本地排除规则；已有业务文档不迁移。
