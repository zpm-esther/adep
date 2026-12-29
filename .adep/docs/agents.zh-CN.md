# ADEP 角色目录与调度指南（v1.5 基线）

> v1.6 完整 54 角色及职责见[完整研发团队手册](team.zh-CN.md)。本页保留原有 30 角色、工具边界和兼容规则。

全局原生角色按场景选择，而非每次创建全部角色。主会话继续使用原 Claude Code 系统提示词和全局 CLAUDE.md，不把子 Agent 配置为默认主会话。所有角色 `model: inherit`，不固定付费模型；重要决策选择可用的强推理模型由 Leader 与用户决定。

| 原生角色 | 能力类别 | 阶段 | 适用场景 |
| --- | --- | --- | --- |
| `adep-product` | 需求与产品分析 / read | S1/R0–R2 | 需求模糊、业务规则、验收标准、用户故事 |
| `adep-researcher` | 源码与技术调查 / research | S0–S3/R1 | 陌生代码库、依赖/API 核实、技术事实调查 |
| `adep-architect` | 系统与领域架构设计 / read | S3/R3–R6 | 跨模块、领域建模、插件化、接口及系统架构 |
| `adep-critic` | 独立反方设计审查 / read | S3/R5 | 重要架构、技术选型、复杂业务、高风险设计 |
| `adep-implementer` | 通用业务实现 / write | S5–S6 | 无更匹配专业角色的业务、命令行、工具及通用模块 |
| `adep-backend` | 服务端与业务逻辑 / write | S5–S6 | Java、Go、Python、Node 等服务、领域与应用层 |
| `adep-frontend` | Web 前端与交互 / write | S5–S6 | 页面、组件、状态管理、可访问性与浏览器交互 |
| `adep-mobile` | 移动端与桌面客户端 / write | S5–S6 | Android、iOS、跨端、桌面客户端 |
| `adep-api-integration` | API、SDK 与系统集成 / write | S5–S6 | 第三方 API、SDK、Webhook、服务间契约 |
| `adep-database` | 数据库与持久化 / write | S5–S6 | SQL、索引、数据模型、ORM、事务、存储 |
| `adep-migration` | 数据与版本迁移 / write | S3/S5–S6 | 数据库迁移、协议升级、数据修复、兼容演进 |
| `adep-data-engineer` | 数据工程与处理链路 / write | S5–S6 | ETL、流处理、批处理、数据质量及数据管道 |
| `adep-ai-rag` | AI、RAG 与模型工程 / write | S3/S5–S6 | LLM、Agent、文档解析、检索、向量化、模型集成 |
| `adep-distributed` | 分布式系统与并发 / write | S3/S5–S6 | 消息队列、调度、分布式锁、缓存、并发与一致性 |
| `adep-network-protocol` | 网络通信与协议 / write | S3/S5–S6 | TCP/UDP、网络服务、序列化、协议编解码及连接管理 |
| `adep-embedded` | 嵌入式、机器人与硬件接口 / write | S3/S5–S6 | 固件、驱动、实时控制、设备通信及机器人 |
| `adep-devops` | 构建、CI/CD 与开发环境 / write | S5–S6 | 构建工具、容器、CI、依赖、开发环境和发布管道 |
| `adep-infrastructure` | 基础设施与平台工程 / write | S3/S5–S6 | IaC、Kubernetes、云资源、网络拓扑与可观测性 |
| `adep-security-reviewer` | 安全与隐私独立审查 / read | S3/S8 | 认证授权、数据隔离、凭据、隐私及供应链风险 |
| `adep-performance` | 性能与容量验证 / verify | S2/S3/S7 | 慢查询、延迟、吞吐、内存、热点及容量瓶颈 |
| `adep-reliability` | 可靠性与故障恢复验证 / verify | S3/S7 | 超时、重试、熔断、故障注入、恢复、可观测性 |
| `adep-incident` | 生产故障分析与应急方案 / read | S1–S3/R1–R6 | 线上事故、回归、异常日志及紧急修复 |
| `adep-tester` | 测试设计与自动化测试 / write | S5 | 单元、契约、集成、回归、属性与边界测试 |
| `adep-qa` | 独立集成与端到端验收 / verify | S7 | 实际运行、端到端、交互验收、跨模块验证 |
| `adep-reviewer` | 独立代码与架构审查 / read | S8 | 最终 diff、SOLID、业务正确性、规则与设计审查 |
| `adep-accessibility` | 可访问性与交互独立审查 / read | S3/S8 | 无障碍、表单、键盘、语义、焦点及交互一致性 |
| `adep-refactor` | 受控重构与技术债治理 / write | S5–S6 | 重复代码、职责边界、模块拆分、性能相关重构 |
| `adep-dependency` | 依赖与供应链调查 / research | S2/S3 | 框架升级、弃用 API、许可、漏洞及兼容性 |
| `adep-docs` | 技术文档与知识沉淀 / write | S5/S9 | 接口文档、架构知识、用户手册、运维说明 |
| `adep-release` | 发布准备与交付审查 / read | S7–S9 | 版本发布、变更日志、部署计划、回滚与交接 |

## 选择与组合

| 任务 | 建议最小组合（按真实风险增减） |
| --- | --- |
| 需求不清或只读技术判断 | product / researcher；高风险设计加 architect、critic，不进入实现 |
| 普通后端 Bug | backend（含 TDD）或 tester + backend；按风险独立 reviewer |
| 全栈复杂功能 | researcher、architect、critic；backend + frontend 分离写入；qa、reviewer |
| 数据库变更 | database / migration；critic、tester、qa，必要时 security-reviewer |
| RAG 系统扩展 | ai-rag、data-engineer 或 backend；critic、tester、qa；核对插件启禁用与评估集 |
| 高并发或分布式 | distributed、network-protocol（按需）；critic、reliability、performance、reviewer |
| 客户端与硬件 | mobile / embedded；tester、qa；实机不可用明确阻塞或未验证 |
| CI、容器、IaC | devops / infrastructure；security-reviewer、qa、release；无生产 apply/deploy |
| 安全缺陷 | security-reviewer 调查；合适领域实现 Agent 修复；独立 security-reviewer 复核、qa |
| 生产故障 | incident + researcher；确认止损授权后由 Leader 组织相应领域修复、reliability 与独立 reviewer |
| 依赖升级 | dependency 调查，devops 或对应实现角色负责实际安装验证，tester、reviewer |
| 重构 | refactor、tester、reviewer；复杂改动先 architect / critic |
| 发布或文档 | docs、release，按需 qa；Leader 承担最终交接及获授权的发布 |

角色可兼任不冲突职责；设计者不能独立审自己方案，实现者不能独立审自己代码。没有合适角色时使用 implementer 或 researcher 并传入领域专属契约；工具受限时按原 §9.2 真实降级，不得把单 Agent 自查冒充独立审查。

## 权限与工作区

- `read` 仅允许 Read/Grep/Glob/SendMessage；`research` 额外允许公开 WebSearch/WebFetch。两类均无 shell、写入或任意 MCP 工具。
- `write` 具备 Read/Grep/Glob、Bash/PowerShell、Edit/Write、SendMessage，定义 `isolation: worktree`。这是工具面限制，不是文件级安全沙箱；shell 可写文件。实际工作区、授权目录及外部系统隔离仍须由 Leader 和运行环境控制。
- `verify` 允许 shell 运行测试但无直接 Edit/Write；不能称为强制只读。必须在隔离测试工作区执行，必要时由 Leader 显式请求 worktree 或准备其他隔离目录；只写指定测试产物，不改业务代码。
- 所有角色均不开放 Agent（禁止默认递归组队）、任意 MCP、部署或生产连接工具；不设置 `bypassPermissions`、不修改全局权限、不主动启用实验性 Agent Teams。父会话权限与项目策略仍生效。若用户/管理员另行配置或覆盖同名 Agent，实际权限可能不同，应使用 /agents 核对。
- 原生 worktree 默认可能来自默认分支而非父会话 HEAD。每次写入前核对实际路径、HEAD、依赖及文件归属；不匹配应由 Leader 安全准备正确基线，不自动 reset 或复制未提交改动。Agent Teams 使用带 name 的调用可能绕过仅在 frontmatter 声明的隔离；并行写入应在调用时明确请求 worktree（实际工具支持时），或采用 Leader 已验证的独立工作区。不能安全隔离则按原规则串行/阻塞。
- 只读任务不初始化工作树。写入任务的本地状态由该工作树的 Leader/唯一授权协调者按全局 CLI 初始化并登记；子 Agent 不修改全局状态。若没有安全机制准备新工作树，先报告而不是在错误基线上开发。实际 Agent ID/唯一实例名与任务 ID 对应，避免同角色多实例混淆。
- 子 Agent 通过 SendMessage（可用时）或最终工具结果提交证据，Leader 负责状态 CLI 记录。现有 SubagentStop/TaskCompleted 门禁及循环保护不变；同步返回模式可能先触发提示，Leader 应根据真实结果登记而不是伪造。禁止手工覆盖 state.json。

## 运行验证与兼容

一次全局安装后，重启 Claude Code，使用 `/agents` 检查用户级 `adep-*` 角色、`/hooks` 检查八类事件。项目/管理员同名定义可能优先。若运行环境不提供某工具，按实际可用工具处理；不承诺所有旧版、插件、Agent Teams 或企业策略都支持所有特性。

建议在临时 Git 项目中先做只读 researcher/critic 调用、再做隔离 backend + reviewer + qa，确认实际工具列表、工作树基线、子任务证据、Push 拦截及回收。无真实客户端时，静态格式校验与模拟测试不能替代该步骤。

官方参考：<https://code.claude.com/docs/en/sub-agents>，<https://code.claude.com/docs/en/agent-teams>。
