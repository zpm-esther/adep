# Changelog

## v1.9.0-beta.4 — 2026-12-29

- 短入口将重复的协议正文改为按行定位，完整入口和执行模式不变。
- 启动按交接章节提取当前事项，摘要与 `tasks --open` 使用相同排序。支持版本检查、按实际显示条数翻页和 `outline` 原文定位。
- 支持按六个层级补读。当前检索和审计跳过历史目录，文档检索与状态更新分别加锁。索引可重建。
- 随包文档、测试报告和新增项目说明统一归入 `.adep/docs/`，私有项目产物归入 `.adep/runtime/`。保留原始交接与旧版本的恢复材料。检查目录边界、备份归属和未完成事项。
- [本版验证](.adep/docs/TEST-RESULTS.md) · [上一版记录](.adep/docs/test-results-v1.9.0-beta.3.md)

## v1.9.0-beta.3 跨语言复杂度审查

函数、类型、文件、参数、嵌套及两类复杂度仅供参考。新增可选的度量解释命令，不增加运行时拦截。参见[审查指南](.adep/docs/quality.zh-CN.md)。

## v1.9.0-beta.2 — 2026-12-24

- 增加分层检索、角色排序、分页、约束与决策审计、索引重建和归档核验。
- 已完成任务重置时先保存原文与私有状态。
- 修正报告检查点测试的路径规范化，读写入口统一 resolve。

## v1.9.0-beta.1 — 2026-12-23

- 区分结束回复与结项。增加会话模式、认领及显式接管、状态版本、验收快照和任务执行编号。
- 新增 doctor、阶段墙钟时间统计和旧安装副本清理。修正 Git 参数误判。
- [上版测试记录](.adep/docs/test-results-v1.8.0-beta.4.md)

## v1.8.0-beta.4 — 2026-12-17

- 新增 UserPromptSubmit。默认 FULL，用户可限定本次使用 LITE 或 OFF。旧任务、状态恢复及双层推送保护保留。
- 新增跨平台交付规范，合入 Windows 8.3 路径断言修正，保留 stamp 换行保护。
- 增加模式隔离和真实本地推送回归，旧版记录见 [beta.3](.adep/docs/test-results-v1.8.0-beta.3.md)。

- 成功全局部署后，按文件保留最近两份安装备份，包含历史积压清理。增加只读预览和轮换回归。

## v1.8.0-beta.3 — 2026-12-17

- 保存每个工作树的阶段、子任务和压缩前检查点。SessionStart 提供受限续接摘要，识别未验收、旧实例和版本差异。
- 增加 state brief、note、sync、checkpoint 与 recover --checkpoint。保留原备份恢复语义。
- 修正 stamp 重复转换 CRLF 和丢失 BOM 的问题。增量交接区校验兼容 Git 换行转换。
- 增加 16 项回归，旧测试和角色不变。详见[续接手册](.adep/docs/resume.zh-CN.md)。

## v1.8.0-beta.2 — 2026-12-17

- 全局协议及 54 份角色原文按序保留。区分追问、偏好、约束、反证与硬冲突，为各角色添加不同的实际反例。
- 默认完整安装，新增可选 `global --compact`，保留完整协议并在短入口生成连续的行号索引。
- 严格区分待验收与已验收。S9 落盘前与 Stop 复核相同交付条件。返工、恢复等操作使旧结论失效。新增 `state reopen`。已结项后开启新任务需先核对并显式 reset。
- 修正同角色多实例匹配、空命令与示例误判、未入索引的 TODO、不可执行的原生 Hook、被忽略的交接及已跟踪的本地状态文件检查。
- 完善安装前检查、保留无关 Hook、减少重复写入。根目录旧文档迁移排除代码示例，冲突先于新 Hook 写入。
- 保留全部 45 项原测试，新增 23 项。旧验证记录原样存入 [beta.1 历史记录](.adep/docs/test-results-v1.8.0-beta.1.md)。升级差异见[安装指南](.adep/docs/installation.zh-CN.md)。

## v1.8.0-beta.1 — 2026-12-17

- 新增 P0–P9 生产质量检查，强化全部 54 个角色，覆盖循环 I/O、多实例、用户体验及适度设计。
- 保留原有 Hooks、安装器、工作区与 Git 门禁。

## v1.7.0-beta.1 — 2026-12-17

- 交接路径统一至 `.adep/`，同步 Git 快照与初始化。
- 旧版文档对迁移、冲突保护、运行目录本地排除。

## v1.6.0-beta.1 — 2026-12-17

- 增量扩展为 54 个专业角色：原 30 个全部保留并强化专业职责契约，新增 24 个角色。
- 新增职责覆盖矩阵、专业路由、UI/UX 设计及独立视觉验收闭环。
- 扩展安装器固定角色清单及测试；原 Hooks、settings、状态机制和 Git 推送校验保持不变。
- 完整角色/场景手册与安装文档；不自动授权外部工具，不虚构实际客户端或生产验证。

## v1.5.0-beta.1 — 2026-12-17

- Add 30 native user-level specialist agents with role-scoped instructions, tool allowlists and Worktree defaults for writers.
- Clarify Leader-first responsibilities, child role scope, evidence transfer, independent review, runtime baseline and Agent Teams caveats.
- Extend global installer with safe role deployment, collision preflight, backups and an offline integrity check; preserve existing hooks and project state.
- Add agent catalogue, scenario routing, compatibility notes and installation regression tests.

## v1.4.0-beta.1 — 2026-12-16

- Add mandatory core-flow protection, multi-workflow architecture records, extension classification and configurable plug-in behavior.
- Integrate architecture decisions and regression evidence into S0–S9, G2/G3/G7/G8/G9, existing design records and handoff.
- Require actual enable/disable, replacement and failure-path checks where applicable; retain minimal design and security invariants.
- Preserve all previous normative rules, executable hooks, installer, settings, templates and tests. No new runtime gate or state migration.

## v1.3.0-beta.1 — 2026-12-16

- Require evidence-based reasoning and decision discipline (R0–R7) for substantial technical questions and development designs.
- Require independent pre-implementation critique for complex/high-risk decisions when subagents are available; document actual findings and resolution.
- Add classified-task design record CLI and G3 structural checks on stage updates and final delivery; invalidate stale records on rollback, level changes and recovery.
- Strengthen Worktree isolation policy, retaining explicit permission and safe serial fallback.
- Preserve v1.2 concurrency-safe state handling, existing hook configuration, project initialization and all push/handoff checks.

## v1.2.0-beta.1 — 2026-12-15

- Distinguish malformed hook stdin from damaged project state; parse UTF-8 bytes with BOM support.
- Explicit event arguments make PostToolUse diagnostics advisory even for malformed payloads; strict push and task checks remain.
- Add locked, atomic state CLI, previous-valid backup, explicit recovery and repair, and metadata-only diagnostics.
- Preserve existing project state and the one-command global upgrade.
- Add malformed input, Unicode, event mismatch, concurrent updates and recovery tests.

## v1.1.0-beta.1 — 2026-12-15

First public beta, packaged from the ADEP v1.1 Final local distribution.

- Add bilingual project READMEs, MIT license, architecture/workflow documentation, contribution and security guidelines, issue/PR templates, and a GitHub Actions platform matrix.
- Preserve the original v1.1 protocol, hook implementation, installer, templates, and regression tests.
- Retain one-time global installation, Leader-owned project initialization, worktree isolation, and no-exception handoff checks before authorized pushes.
- Document rollback, limitations, local security boundaries and unverified host integrations.

This is a packaging release, not a claim of new runtime features or full cross-platform validation. The existing protocol version remains v1.1.
