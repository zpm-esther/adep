# ADEP — 智能体研发执行协议

**让 AI 不仅能编写代码，还能组织、验证并持续交付软件。**

[English](README.md) · [详细安装与使用](.adep/docs/installation.zh-CN.md) · [开发流程](.adep/docs/workflow.md) · [架构说明](.adep/docs/architecture.md)

![版本](https://img.shields.io/badge/release-v1.9.0--beta.4-orange) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![许可证](https://img.shields.io/badge/license-MIT-green)

ADEP（Agentic Development Execution Protocol）是一套面向 AI 编程智能体的研发执行协议。当前落地平台为 Claude Code + Git，通过全局提示词、生命周期 Hooks、项目状态与 Git 原生门禁，将需求、设计、实现、验证、审查和交接连接起来。

## v1.9.0-beta.4 渐进式读取

在解压后的 adep 目录执行 `python install.py global --compact`，重启 Claude Code。按需入口保留完整协议和默认 FULL 流程。想常驻完整原文可用 `python install.py global`。两者都会替换全局 CLAUDE.md。已有自定义入口用 `--keep-claude` 手工合并。

新会话优先看约束、未验收任务、下一步与阻塞。按需查看模块、决策和证据，追溯时再查历史。ADEP 生成的项目文档进 `.adep/docs/`，原有业务文档原地保留。详见[六层读取与归档](.adep/docs/memory.zh-CN.md)、[升级说明](.adep/docs/installation.zh-CN.md)与[验证记录](.adep/docs/TEST-RESULTS.md)。

## v1.9.0-beta.3 跨语言复杂度审查

函数、类型、文件、参数、嵌套及两类复杂度仅供参考。新增可选的度量解释命令，不增加运行时拦截。参见[审查指南](.adep/docs/quality.zh-CN.md)。

## v1.9.0-beta.2 分层知识与归档

首次 FULL 开发在已初始化项目执行 `memory init`。使用 `state show --summary`、`memory tasks` 和 `memory context --module parser --role backend` 分页接手。结项后 reset 自动保留交接原文和本地状态，仅轮换明确标记区。检查点读写统一规范化工作树路径。详见[知识与归档手册](.adep/docs/memory.zh-CN.md)。

## v1.9.0-beta.1 升级

本版支持会话级模式、只读问答、进度检查点、会话认领、过期回报拦截和验收快照。详见[会话与验收](.adep/docs/modes.zh-CN.md)。

**全局安装直接覆盖受管文件，成功后清理可识别的旧安装备份。** 先用 `python install.py backups --preview` 查看清单。自定义全局规则请用 `--keep-claude` 并手动合并。项目状态和恢复副本保留。在已初始化的项目运行 `python install.py doctor 项目路径` 排查重复入口。

## 历史 v1.8.0-beta.4 单次开发模式

默认 FULL，原有约定全部适用。把 `[ADEP:LITE]` 或 `[ADEP:OFF]` 放在任务开头即可简化或停用本次开发流程。也支持“本次开发不使用 ADEP 规范。”。下一条普通消息恢复 FULL，跨轮继续用 `[ADEP:CONTINUE]`。保留项目约束和 Git 推送门禁。详见[模式与实例](.adep/docs/modes.zh-CN.md)。

本版同时将 Windows 短路径、换行、编码、文件锁与 Shell 差异纳入 §5.1。以下开发流程和初始化说明默认针对 FULL。


## v1.8.0-beta.3 跨会话续接

同一工作树内，新会话可直接说“继续上次任务”。阶段与子任务登记后保存本地检查点，压缩前刷新。Leader 核实分支、差异、实例与授权，通过增量笔记更新交接。修复 Windows CRLF 重复转换。详见[接续手册](.adep/docs/resume.zh-CN.md)与[验证记录](.adep/docs/TEST-RESULTS.md)。

## v1.8.0-beta.2 历史变化

- 保留全局协议与 54 个角色原文，补充质疑、改判、纠错与专业反例。查看[场景验收](.adep/docs/scenarios.zh-CN.md)。
- 子任务先交证据再验收，完成前即检查 S9。已结项任务可保留清单返工。同角色多实例优先按真实 ID 匹配。加强交接、活动任务和本地文件保护。
- 完整入口仍为默认。可用 `python install.py global --compact` 切换为按需阅读入口，完整协议与角色仍在本地。详见[升级说明](.adep/docs/installation.zh-CN.md)和[实际验证记录](.adep/docs/TEST-RESULTS.md)。

## 核心能力

- 多核心流程保护与可插拔架构治理：持久化核心流程及扩展点，独立可选扩展必须支持配置启禁用，必要可替换能力通过稳定契约选择实现。

- R0–R7 分析决策协议：反迎合、证据优先、根因调查、替代方案、反例驱动和实现前反方审查，覆盖复杂只读技术讨论。
- L2/L3 设计记录结构门禁：新登记任务缺少论证证据时禁止 CLI 进入 S4–S9 或通过最终 Stop；不把结构检查当作技术正确性的证明。
- Worktree 隔离策略：L2 默认使用，L3 在环境允许时必须使用，多个并行写入者隔离开发。
- S0–S9 研发主流程、G0–G9 主流程门禁、D1–D4 团队门禁。
- Leader 负责技术决策、任务拆解、真实委派、证据验收及整体交付；具备代理工具时，L3 可拆分复杂任务必须委派，并安排独立审查。
- 一次全局安装，Leader 在正式开发时自主初始化各项目，遇到权限或已有 Hook 冲突时安全处理。
- 文档先行、TDD、实际运行验证、代码与架构审查及失败回退。
- TODO / HANDOFF / TODO-FIN 零成本交接目标，跨会话恢复真实状态。
- 每次 Push 前双层交接门禁，SHA256 快照绑定防止已绑定交接与后续代码变更不一致。
- 9 类 Claude Code Hooks、Git 原生 pre-push，以及每个 worktree 独立的本地状态。

## 快速安装

要求 Python 3.10+、Git 和支持相关 Hook 的 Claude Code（建议 v2.1.295+）；Windows 需要 Git for Windows / Git Bash。

下载或克隆本仓库，在根目录执行：

```bash
python install.py global
```

**只需全局安装一次。** 安装器会安装全局 CLAUDE.md、合并 settings.json，并部署校验脚本、初始化工具和模板。默认替换全局规则；希望保留自己的规则并手动合并时使用 `--keep-claude`。其他 Hook 和无关配置保留。

重启 Claude Code，运行 `/hooks` 查看事件。随后在测试项目中提出开发需求，由 Leader 在 S0 自行检查并初始化项目。不要求用户重复安装；初始化不等于获得提交、推送授权。

详细命令、PowerShell 使用方法、交接模板、第三方 Hook 冲突、Worktree、快照及配置回滚说明见[完整使用指南](.adep/docs/installation.zh-CN.md)。

## 历史 v1.6 完整专业团队升级

一次全局安装部署 54 个专业子 Agent（原有 30 个逐一增强，新增 24 个）。每个角色均定义专业输入、执行判断、职责禁区、专项验收证据与协作对象。Leader 按实际影响和风险组队，新增 UI/UX 设计、设计体系、真实视觉验收及其他专项闭环。详见[完整角色及场景手册](.adep/docs/team.zh-CN.md)。不捆绑浏览器、设计工具或生产访问凭据。Hooks、状态及推送门禁不变。

## 历史 v1.5 升级

一次全局安装同时部署 30 个原生专业子 Agent。Leader 仍是主会话，按任务动态选择角色；只读、验证、写入能力分别限定，写入角色默认 Worktree。重启后 `/agents` 核对；详见[角色目录与场景调度](.adep/docs/agents.zh-CN.md)。未管理的同名角色冲突时安装前阻断，其他角色不覆盖。Shell 权限不是文件级沙箱。

## v1.4 架构治理（历史）

已有用户执行相同的全局安装命令即可升级。v1.4 新增第 4.1 节架构治理规范，原有规则与全部执行代码保留；详见[核心流程与扩展点指南](.adep/docs/core-flows.zh-CN.md)。默认配置插拔可通过重启生效，不强制热插拔；新增架构约束由 Leader 执行，未增加专用语义 Hook。

v1.3 已有能力：新增 R0–R7 分析决策协议、Critic Agent、设计记录门禁及 Worktree 隔离规范；保留 v1.2 的 UTF-8/BOM 输入解析、明确异常来源、PostToolUse 非阻断诊断、带进程锁及原子写入的状态 CLI、显式备份恢复/重建。Push 双层门禁未放宽。详见[状态维护与恢复](.adep/docs/installation.zh-CN.md#41-v12-状态维护与故障恢复)。

## 开发流程

```mermaid
flowchart TD
    A[用户需求] --> B[S0–S3 上下文与技术方案]
    B --> X[R0–R7 证据与反方审查]
    X --> C{设计门禁及用户确认?}
    C -->|设计不通过| X
    C -->|设计通过但需确认| D[用户确认]
    D --> E[S4 Leader 拆解与委派]
    C -->|是| E
    E --> F[S5 文档和失败测试]
    F --> G[S6 实现]
    G --> H[S7 真实运行验证]
    H --> I[S8 独立审查]
    I --> J{通过门禁?}
    J -->|否| B
    J -->|是| K[S9 交接与交付]
    K --> L[已授权 Push 前双层交接检查]
```

失败按根因回到相应阶段，不要求所有失败都重走全部流程。无可用 Agent 工具时按协议降级，不能虚构委派。全局协议默认采用 Devin 协作名称和简体中文工程规范；可按需要调整个人偏好，但脚本要求的交接标题暂为中文。

## 测试与发布状态

```bash
python -m unittest discover -s tests -v
```

当前为 **v1.9.0-beta.4 公开测试版**。已有 Linux 实际 Git 测试及模拟事件用例；GitHub Actions 提供 Linux、Windows、macOS 测试矩阵，运行结果以仓库实际 CI 为准。尚未完成真实 Claude Code 客户端端到端验证及其他插件兼容性验证。

提示词不等同于不可绕过的状态机；设计记录仅检查结构，旧版活动状态可兼容恢复，Worktree 和独立反方审查仍由规则约束，并非每次工具调用均受程序化拦截；本地 Hooks 不是安全沙箱，也不能证明交接文字或测试证据的真实性。标签、删除引用、镜像推送默认不支持。需要强制远程策略时应独立配置服务端检查。

## 其他文档

| 文档 | 内容 |
| --- | --- |
| [CLAUDE.md](CLAUDE.md) | 完整全局研发协议 |
| [安装与使用指南](.adep/docs/installation.zh-CN.md) | 全量中文操作说明 |
| [架构说明](.adep/docs/architecture.md) | 分层、状态和信任边界 |
| [开发流程](.adep/docs/workflow.md) | 阶段和 Leader 职责 |
| [分析与决策](.adep/docs/decision.zh-CN.md) | R0–R7、结构化设计记录及示例 |
| [测试记录](.adep/docs/TEST-RESULTS.md) | 已执行的测试与限制 |
| [首次发布指南](.adep/docs/publishing.zh-CN.md) | GitHub 仓库创建与发布步骤 |
| [版本记录](CHANGELOG.md) | 公开发布变更 |
| [贡献指南](CONTRIBUTING.md) | 反馈、测试、PR 规范 |
| [安全说明](SECURITY.md) | 安全问题报告与配置风险 |

MIT 许可证，详见 [LICENSE](LICENSE)。项目源于发起人制定的工程规则，并借助 AI 完成体系化设计与实现。与 Anthropic、OpenAI 或 Git 项目无官方隶属关系。


## Production engineering / 生产级工程治理

P0–P9 专项检查与 54 个角色职责增强：[生产级工程治理](.adep/docs/production.zh-CN.md)。P 项由角色按证据判断。beta.2 另加强了任务、交接与 Git 结构检查。
