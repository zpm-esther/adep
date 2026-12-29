# ADEP v1.8.0-beta.4 完整研发团队职责与调度手册

主会话 Team Leader 负责目标、架构、调度、门禁、集成、最终交接；用户保留业务决策、授权和风险接受权。下表是 54 个按需选择的子 Agent，不是固定同时运行的团队，也不是 54 个独立模型。每个角色文件包含专业输入、执行判断、职责禁区、专项验收证据、协作与移交；共同工程规则继续适用。只读设计者可输出设计规格，不能假装已创建外部设计文件；授权写入角色负责落地设计文档。权限类别详见[角色指南](agents.zh-CN.md)。

## 完整角色目录

| 原生角色 | 工具类别 | 职责与阶段 | 主要交付物 |
| --- | --- | --- | --- |
| `adep-accessibility` | read | 可访问性与交互独立审查；用于无障碍、表单、键盘、语义、焦点及交互一致性。阶段：S3/S8。 | 元素定位、适用要求、严重度、复现与未验证项 |
| `adep-ai-evaluator` | verify | AI 与模型独立评估；用于LLM/RAG、Agent、ML 模型质量与安全评估。阶段：S3/S7–S8。 | 可复现评估配置、实际指标、失败案例、差异与风险 |
| `adep-ai-rag` | write | AI、RAG 与模型工程；用于LLM、Agent、文档解析、检索、向量化、模型集成。阶段：S3/S5–S6。 | 实际 diff、启禁用回归、评估版本与失败样例 |
| `adep-api-integration` | write | API、SDK 与系统集成；用于第三方 API、SDK、Webhook、服务间契约。阶段：S5–S6。 | 接口 diff、契约与模拟/沙箱证据、失败与重试测试 |
| `adep-architect` | read | 系统与领域架构设计；用于跨模块、领域建模、插件化、接口及系统架构。阶段：S3/R3–R6。 | 架构契约、决策证据、反例、风险与验收计划 |
| `adep-backend` | write | 服务端与业务逻辑；用于Java、Go、Python、Node 等服务、领域与应用层。阶段：S5–S6。 | 后端 diff、契约/负向/集成测试、真实运行结果 |
| `adep-build-engineer` | write | 构建与制品工程；用于编译、打包、依赖锁、可复现构建、制品完整性。阶段：S5–S6。 | 构建/打包 diff、实际制品及哈希、安装测试与平台限制 |
| `adep-business-analyst` | read | 业务与领域分析；用于复杂业务规则、状态流转、跨部门流程、领域术语。阶段：S1–S3。 | 业务流程图或文字模型、决策表、术语表、可验证业务验收项、待决问题 |
| `adep-compatibility-qa` | verify | 兼容性与跨平台独立验收；用于浏览器、OS、设备、版本、协议兼容。阶段：S7–S8。 | 版本/平台矩阵、实际证据、回归复现及未验证组合 |
| `adep-critic` | read | 独立反方设计审查；用于重要架构、技术选型、复杂业务、高风险设计。阶段：S3/R5。 | 反方报告、可证伪反例、证据定位、阻塞与复审条件 |
| `adep-data-analyst` | verify | 数据分析与业务指标验证；用于业务指标、报表、实验效果、数据质量分析。阶段：S1–S3/S7。 | 指标定义、可复算查询/脚本、样本范围、结果及局限 |
| `adep-data-engineer` | write | 数据工程与处理链路；用于ETL、流处理、批处理、数据质量及数据管道。阶段：S5–S6。 | 管道 diff、样本/批量/重放测试、数据质量与清理证据 |
| `adep-database` | write | 数据库与持久化；用于SQL、索引、数据模型、ORM、事务、存储。阶段：S5–S6。 | DDL/查询 diff、测试库执行计划、事务与回归证据 |
| `adep-delivery-coordinator` | read | 研发计划与依赖协调；用于大型交付、跨模块依赖、团队瓶颈、里程碑。阶段：S4/S7–S9。 | 依赖图、责任建议、风险清单、基于证据的计划调整建议 |
| `adep-dependency` | research | 依赖与供应链调查；用于框架升级、弃用 API、许可、漏洞及兼容性。阶段：S2/S3。 | 来源/版本、升级方案、影响与验证命令 |
| `adep-design-system` | write | 设计系统与组件工程；用于Design Token、主题、共享组件、组件文档。阶段：S3/S5–S6。 | token/组件 diff、示例与契约、主题和组件测试、迁移影响 |
| `adep-desktop` | write | 原生桌面客户端工程；用于Windows/macOS/Linux 客户端、Electron、Qt、系统集成。阶段：S5–S6。 | 实现 diff、平台构建及实机证据、打包限制、资源关闭证据 |
| `adep-devops` | write | 构建、CI/CD 与开发环境；用于构建工具、容器、CI、依赖、开发环境和发布管道。阶段：S5–S6。 | 配置 diff、实际构建/测试、回滚与失败证据 |
| `adep-distributed` | write | 分布式系统与并发；用于消息队列、调度、分布式锁、缓存、并发与一致性。阶段：S3/S5–S6。 | 协议/调度 diff、并发与故障测试、状态不变量 |
| `adep-docs` | write | 技术文档与知识沉淀；用于接口文档、架构知识、用户手册、运维说明。阶段：S5/S9。 | 文档 diff、链接/示例检查、未验证内容 |
| `adep-embedded` | write | 嵌入式、机器人与硬件接口；用于固件、驱动、实时控制、设备通信及机器人。阶段：S3/S5–S6。 | 代码 diff、目标构建、仿真/实机证据和限制 |
| `adep-frontend` | write | Web 前端与交互；用于页面、组件、状态管理、可访问性与浏览器交互。阶段：S5–S6。 | 页面 diff、组件/交互测试、运行截图或明确未验证 |
| `adep-game` | write | 游戏与实时交互工程；用于游戏逻辑、引擎、帧循环、实时模拟。阶段：S3/S5–S6。 | 实现 diff、场景运行证据、帧与资源测试、平台限制 |
| `adep-implementer` | write | 通用业务实现；用于无更匹配专业角色的业务、命令行、工具及通用模块。阶段：S5–S6。 | 实际 diff、对应验收证据、风险与未完成项 |
| `adep-incident` | read | 生产故障分析与应急方案；用于线上事故、回归、异常日志及紧急修复。阶段：S1–S3/R1–R6。 | 事件时间线、根因假设、证据、止损与复盘建议 |
| `adep-infrastructure` | write | 基础设施与平台工程；用于IaC、Kubernetes、云资源、网络拓扑与可观测性。阶段：S3/S5–S6。 | IaC diff、计划及风险、环境验证与回滚 |
| `adep-localization` | write | 国际化与本地化工程；用于多语言、区域格式、RTL、翻译资源。阶段：S5–S6。 | 资源及适配 diff、语言切换与长文本测试、需人工语言审核项 |
| `adep-migration` | write | 数据与版本迁移；用于数据库迁移、协议升级、数据修复、兼容演进。阶段：S3/S5–S6。 | 迁移 diff、数据对账、回滚演练及限制 |
| `adep-ml-engineer` | write | 机器学习与模型工程；用于传统 ML、训练推理、特征、模型部署适配。阶段：S3/S5–S6。 | 训练/推理 diff、数据与模型版本、实验配置、指标和限制 |
| `adep-mobile` | write | 移动端与桌面客户端；用于Android、iOS、跨端、桌面客户端。阶段：S5–S6。 | 客户端 diff、设备矩阵、实际交互和构建证据 |
| `adep-network-protocol` | write | 网络通信与协议；用于TCP/UDP、网络服务、序列化、协议编解码及连接管理。阶段：S3/S5–S6。 | 编解码/连接 diff、抓包或测试证据、边界与互操作 |
| `adep-observability` | write | 可观测性与诊断工程；用于日志、指标、链路追踪、诊断与告警。阶段：S3/S5–S6。 | 埋点/配置 diff、样例脱敏信号、查询/告警测试及成本说明 |
| `adep-performance` | verify | 性能与容量验证；用于慢查询、延迟、吞吐、内存、热点及容量瓶颈。阶段：S2/S3/S7。 | 实际基准命令、环境、数据、差异和限制 |
| `adep-privacy-reviewer` | read | 隐私、合规与数据治理审查；用于个人信息、数据留存、访问授权、监管约束。阶段：S1/S3/S8。 | 数据风险矩阵、证据位置、待确认政策、整改和验收建议 |
| `adep-product` | read | 需求与产品分析；用于需求模糊、业务规则、验收标准、用户故事。阶段：S1/R0–R2。 | 需求规格、验收矩阵、关键决策与非目标 |
| `adep-qa` | verify | 独立集成与端到端验收；用于实际运行、端到端、交互验收、跨模块验证。阶段：S7。 | 运行版本、实际命令、退出码、证据路径、阻塞与验收结论 |
| `adep-refactor` | write | 受控重构与技术债治理；用于重复代码、职责边界、模块拆分、性能相关重构。阶段：S5–S6。 | 重构 diff、前后测试、行为/契约一致性证据 |
| `adep-release` | read | 发布准备与交付审查；用于版本发布、变更日志、部署计划、回滚与交接。阶段：S7–S9。 | 发布清单、Go/No-Go 依据、回滚与剩余风险 |
| `adep-reliability` | verify | 可靠性与故障恢复验证；用于超时、重试、熔断、故障注入、恢复、可观测性。阶段：S3/S7。 | 故障矩阵、实际复现、恢复证据与缺口 |
| `adep-researcher` | research | 源码与技术调查；用于陌生代码库、依赖/API 核实、技术事实调查。阶段：S0–S3/R1。 | 来源、精确路径/符号、结论、反例及未知 |
| `adep-reviewer` | read | 独立代码与架构审查；用于最终 diff、SOLID、业务正确性、规则与设计审查。阶段：S8。 | 问题等级/路径/证据/原因/建议、阻塞及复审结论 |
| `adep-search-engineer` | write | 搜索与相关性工程；用于全文检索、向量/混合检索、索引与排序。阶段：S3/S5–S6。 | 检索实现 diff、索引/查询验证、相关性与延迟指标、失败切片 |
| `adep-security-engineer` | write | 应用安全与防护实现；用于认证授权、输入校验、密钥管理、漏洞修复。阶段：S3/S5–S6。 | 安全修复 diff、威胁与测试映射、负向测试、剩余风险 |
| `adep-security-reviewer` | read | 安全与隐私独立审查；用于认证授权、数据隔离、凭据、隐私及供应链风险。阶段：S3/S8。 | 风险等级、路径/证据、反例、修复与负向验收 |
| `adep-sre` | write | 站点可靠性与运行治理；用于SLO、容量、运行手册、故障恢复、发布安全。阶段：S3/S5–S6。 | 运行配置/手册 diff、恢复验证、风险及生产待审批步骤 |
| `adep-support-engineer` | read | 技术支持与维护分析；用于用户反馈、问题复现、升级指导、知识库维护。阶段：S1–S3/S9。 | 可复现问题描述、影响、已核实解决路径、文档建议及升级条件 |
| `adep-systems` | write | 系统软件与底层工程；用于C/C++/Rust、操作系统、运行时、内存与系统调用。阶段：S3/S5–S6。 | 代码 diff、构建、边界及资源测试、平台限制 |
| `adep-test-automation` | write | 测试自动化与质量平台；用于端到端自动化、测试工具、稳定性、CI 测试设施。阶段：S5–S6。 | 自动化 diff、RED/GREEN、复现命令、稳定性及覆盖缺口 |
| `adep-tester` | write | 测试设计与自动化测试；用于单元、契约、集成、回归、属性与边界测试。阶段：S5。 | 测试 diff、RED/GREEN 实际输出、覆盖矩阵与缺口 |
| `adep-ui-designer` | read | 视觉与界面设计；用于Web、移动、桌面页面视觉设计。阶段：S3。 | 页面规格、组件状态、尺寸及 token 引用、响应式行为、视觉验收标准 |
| `adep-ui-reviewer` | read | 独立视觉与交互设计审查；用于设计验收、视觉一致性、页面审美和可读性。阶段：S3/S8。 | 带定位的设计问题、证据、严重度及设计/实现结论 |
| `adep-ux-designer` | read | 交互与体验设计；用于复杂页面、用户旅程、信息架构、交互状态。阶段：S2–S3。 | 任务流、线框说明、交互状态表、关键路径及验收场景 |
| `adep-ux-researcher` | research | 用户体验研究；用于用户场景、可用性研究、需求验证。阶段：S1–S3。 | 场景与痛点证据、研究局限、任务优先级、可用性验证方案 |
| `adep-visual-qa` | verify | 真实视觉与浏览器验收；用于页面渲染、视觉回归、响应式及真实交互。阶段：S7。 | 视口/浏览器/版本矩阵、截图路径、复现步骤、视觉差异及未验证项 |

## 职责覆盖与典型协作

Leader 在 S1–S4 建立简明职责覆盖矩阵：工作领域、负责角色、唯一写入负责人、独立审查/验证者、前置交付物、接受条件、实际工具及未覆盖原因。仅选择适用领域，不为没有的需求创建任务；复杂 L3 必须遵守实际委派、独立审查以及隔离要求。任何未覆盖的必要能力必须安排替代角色或记录阻塞，不得假定通用实现者已经完成专项审查。

| 场景 | 输入/设计 | 实现 | 独立验证与交付 |
| --- | --- | --- | --- |
| 新产品、复杂业务 | product、business-analyst、ux-researcher、architect、critic | 领域实现者、docs | tester、qa、reviewer、release |
| Web SaaS / 管理后台 | ux-designer、ui-designer、design-system（共享组件需要时）、critic | backend、frontend、database、test-automation | ui-reviewer、visual-qa、accessibility、security-reviewer、qa |
| 移动端、桌面、多语言 | ux-designer、ui-designer、architect | mobile 或 desktop、localization、design-system | visual-qa、compatibility-qa、accessibility、qa |
| 数据仓库与业务报表 | business-analyst、data-analyst、architect | data-engineer、database、backend、frontend | tester、独立 data-analyst、privacy-reviewer、qa |
| LLM/RAG 与搜索 | researcher、architect、critic | ai-rag、search-engineer、data-engineer、ml-engineer（适用时） | 独立 ai-evaluator、security-reviewer、performance、qa |
| 高并发/分布式 | architect、critic | distributed、backend、network-protocol | reliability、performance、reviewer、qa |
| 网络、机器人、底层软件 | researcher、architect、critic | systems、network-protocol、embedded | tester、reliability、compatibility-qa、qa |
| 游戏与实时模拟 | product、ux-designer、ui-designer、architect | game、systems、frontend 或 mobile | visual-qa、performance、compatibility-qa、qa |
| 安全与隐私 | security-reviewer、privacy-reviewer、critic | security-engineer、领域实现者 | 非实现者 security-reviewer、tester、qa |
| 数据迁移 | architect、critic、privacy-reviewer | database、migration | 独立数据对账、compatibility-qa、reliability、qa |
| 运维与基础设施 | architect、sre、security-reviewer | devops、infrastructure、observability、build-engineer | reliability、qa、release；生产操作由 Leader 在用户授权内组织 |
| 生产事故与维护 | support-engineer、incident、researcher | 领域修复、sre、observability | reliability、reviewer、qa、docs |
| 依赖升级/重构 | dependency、architect、critic（高风险） | build-engineer、refactor、领域实现者 | compatibility-qa、tester、reviewer |
| 大型交付 | delivery-coordinator 辅助 Leader 梳理依赖与关键路径 | 多领域隔离委派 | 独立 QA、reviewer、release，Leader 最终裁决 |

角色名采用表中 `adep-` 前缀。上述是建议组合，不要求每一行的全部角色；同一个人可兼任非冲突工作，但不得独立审查其自身设计或实现。

## 职责边界与验收所有权

以下表格规定相邻职责之间的交付关系。执行者对局部成果负责，Leader 对全局门禁、接收和最终交付负责。用户对关键业务确认、外部系统操作及风险接受保留决定权。

| 职责边界 | 主责执行者 | 交给谁/什么证据 | 不能替代的职责 |
| --- | --- | --- | --- |
| 产品目标与业务规则 | product / business-analyst | Leader、architect；目标、范围、决策表、验收条件 | 产品不替用户确认；领域分析不自行设计数据库 |
| 用户研究与交互 | ux-researcher / ux-designer | ui-designer；真实研究证据、任务流、交互规格 | 不虚构用户反馈，不直接决定视觉实现 |
| 视觉与共享组件 | ui-designer / design-system | frontend、mobile、desktop；视觉规格、组件及 token 契约 | 设计不冒充代码，组件工程不擅改业务或全局品牌 |
| 总体技术设计与反方论证 | architect / critic | Leader；候选设计、假设、反例、独立审查 | 设计者不能担任自己方案的独立审查人 |
| 业务实现与接口 | 相关领域实现角色 / api-integration | tester、qa；实际 diff、接口契约与验证 | 不擅改共享契约或替全局验收 |
| 数据模型与迁移 | database / migration | data-analyst、compatibility-qa；迁移、对账、恢复证据 | 数据库设计不等于生产迁移授权 |
| 模型与检索 | ml-engineer、ai-rag、search-engineer | ai-evaluator；固定版本、评估集与指标 | 实现者不能以训练/调优集代替独立评估 |
| 自动化测试与业务验收 | tester / test-automation / qa | Leader；失败测试、运行结果、验收矩阵 | 测试设施建设不代替独立业务验收 |
| 视觉、可访问性、跨平台 | visual-qa / ui-reviewer / accessibility / compatibility-qa | Leader；截图、问题定位、平台矩阵 | UI 设计者不独立审自己设计；无设备不冒充实机 |
| 安全与隐私 | security-engineer / security-reviewer / privacy-reviewer | Leader；防护 diff、负向测试、风险与政策待确认项 | 实现者不自行批准安全例外或法律认证 |
| 工程构建与部署准备 | build-engineer / devops / infrastructure | release；真实制品、环境验证、回滚 | 构建成功不等于生产部署授权 |
| 可靠性与故障维护 | sre / observability / incident / support-engineer | reliability、Leader；信号、根因、恢复方案和验证 | 未授权不得操作线上；分析与实施证据分开 |
| 计划与最终交付 | delivery-coordinator / release / docs | Leader；依赖、发布清单、可接手文档 | 协调者不得编辑全局状态或取代 Leader 裁决 |

## UI/UX 真实交付链

1. 产品/领域角色定义任务与业务规则；UX 研究不虚构用户研究；UX 设计交付用户路径、线框和交互状态。
2. UI 设计交付可实施规格，明确视觉层级、组件与 token、布局、主题、响应式和状态。设计系统角色仅在确有共享组件/token 需要时实现；独立 UI reviewer 审核重要设计。无可用设计工具时提供文字规格或通过授权文档角色落地线框，不冒充真实设计文件。
3. 前端/移动/桌面实现者不得擅自改变已批准设计；文档与测试先行，复用已有组件。覆盖加载、空、错误、成功、禁用、无权限、刷新恢复和取消（适用时）。
4. Visual QA 在实际固定版本及隔离测试环境打开页面并执行真实交互，提供截图路径、视口/浏览器和错误证据。独立 reviewer 比较实际渲染和批准规格；可访问性、兼容性按实际目标专项检查。无浏览器、设备或截图工具必须标记未验证，不能将编译通过或模拟图当真实验收。
5. Leader 核对原始截图、运行版本、验收项与缺陷闭环；未完成必要验收时只能部分完成或阻塞。真实设计文件/浏览器/设备能力依赖运行环境，本包不捆绑 Figma、Playwright、浏览器或生产访问凭据。

## 职责接口与升级规则

需求及业务规格 → 架构与独立反方 → 设计规格（有界面时）→ 独占写入实现及测试 → 固定版本独立验证 → 审查问题返工 → Leader 接收、集成、交接。共享契约由 Leader 指定唯一负责人；子 Agent 无全局状态写入权或自主发版权。发现职责冲突/新架构决策时向 Leader 升级；Leader 不得直接接受未验证的报告。只读角色不能用 shell；验证角色虽然没有 Edit/Write，shell 并非只读边界。所有任务继承原 R/S/G/D 流程、Worktree 和 Push 门禁。

## 同一角色的多个执行者

按任务 ID 和真实 agent_id 对应结果。同一角色的多个独立实例按各自契约验收。仅有名字时使用能唯一对应的实际队友名称。子 Agent 只递交发现。Leader 记录 ready_for_review，核对结果后再单独标记 accepted。返工先退回 active 并重验。每份角色文件里的反例用于选择核查重点，无关场景不强行执行。真实权限不变。
