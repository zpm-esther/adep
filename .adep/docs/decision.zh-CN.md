# ADEP v1.3 分析与决策指南

完整强制规则见 [CLAUDE.md 第 2.4 节](../../CLAUDE.md)。本指南只帮助理解和调用，不另建一套流程。

## 为什么增加 R0–R7

研发执行流程可以防止跳过测试，却不能保证最初的设计正确。遇到重要技术问题，Leader 必须先明确目标，核实事实，分析机制或根因，比较方案，寻找反例，独立论证，收敛决策，给出可验证结论。复杂只读问题也适用，不因没有代码改动而豁免；简单事实性问题不需要冗长分析报告。

例如用户提出“增加 Redis”，先验证性能目标及瓶颈、查询复用率、数据更新频率和一致性需求；比较保持现状、优化 SQL/索引、本地缓存、Redis 等适用选择。没有真实瓶颈证据时，给出有条件建议和测量方法，不承诺 Redis 一定改善性能。

复杂或高风险设计应在实现前由非方案作者独立提出反例及替代方案（Critic Agent）。Leader 必须核实证据及处置重要分歧。没有真实代理能力时如实自查；不能虚构独立审查。用户确认不代替技术论证。

## 正式开发中的 CLI

下面命令由 Leader 执行，不要求用户手动填写。使用已安装全局脚本（PowerShell 使用实际绝对路径）。

```bash
ADEP="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/adep.py"
python "$ADEP" state update --json '{"status":"active","stage":"S0","level":"L2"}'
# 完成 S0–S2 并取得真实调查证据后进入 S3
python "$ADEP" state update --json '{"stage":"S3"}'
# 完成技术论证、必要的独立审查及确认后，录入真实 JSON
python "$ADEP" state design < .adep/tmp/actual-design-record.json
python "$ADEP" state design-check
# 只有 G3 的技术与结构门禁均通过后，才推进阶段
python "$ADEP" state update --json '{"stage":"S4"}'
```

`.adep/tmp/actual-design-record.json` 是示意路径。输入 JSON 可以由 Leader 在`.adep/tmp/` 内生成，也可用 `--json` 参数传入；不要提交含凭据、原始用户数据或无关隐私的记录。设计证据与来源同步到 HANDOFF 或其引用的项目设计文件，临时 JSON 可在核对后清理。以下为**演示数据**，不得当成任何项目的真实证据：

```json
{
  "problem": "示例程序的输出与已确认需求不一致",
  "constraints": "保持现有入口和返回契约",
  "root_cause": "入口固定输出旧结果",
  "facts": [{"source": "app.py:1", "result": "示例入口输出常量"}],
  "alternatives": [
    {"option": "保持现状", "tradeoff": "无改动，但不能满足新需求"},
    {"option": "局部修正", "tradeoff": "满足需求且不增加依赖"}
  ],
  "decision": "选择局部修正，保留现有入口",
  "counterexamples": "调用方若依赖旧值，需确认兼容契约",
  "uncertainty": "示例中未发现其他调用方，实际项目仍须调查",
  "verification": "运行实际程序并检查输出及回归测试",
  "review_mode": "self",
  "review_ref": "演示环境没有独立 Agent，按规则自查",
  "review_findings": "新增抽象无法改善现有局部问题",
  "resolution": "采用局部修正并保留原入口",
  "critical_open": []
}
```

`review_mode` 可为 `independent` 或 `self`；必须填写真实审查引用、发现及处置。`facts` 非空，至少两项不同选择（可含保持现状），`critical_open` 必须为空才能录入。结构通过不是设计正确的证明。`state design-check` 不执行测试或创建 Agent。

新任务初始 `level` 为 `unclassified`，进入 S4 前须登记；L1 不要求设计记录。新登记 L2/L3 状态在推进 S4–S9 时检查设计记录，最终 Stop 同样检查。变更级别或从后续阶段退回 S0–S3 时清除旧设计记录，恢复/重建也清除。若在 S3 内部发现设计证据失效，先回退 S2，再进入 S3 重新登记核实后的设计。活动任务不得降级绕过门禁。旧版本正在进行且未登记级别的任务可继续兼容运行，重新设计时按真实级别迁移；新任务经 S0 或 reset 进入新规则。

Worktree 独立状态需由对应 Leader/代理协调初始化、登记适用级别和经核对的共享设计证据（不可复制过时记录）。只读咨询不创建工作树；并行写入任务使用独立工作区；集成及提交仍需相应授权。

## 边界

本版不声称能检查模型内部思考深度、验证证据真实性或拦截所有代码写入。PostToolUse 仍是提醒，Push 仍采用双层门禁。Worktree、实际独立审查和重要只读问题依赖提示词遵守。应选择具备足够推理能力的模型，并以源码、实验及独立审查评价决策质量。

## v1.4 架构决策补充

架构相关决策还需依据第 4.1 节分类核心流程与扩展需求，使用既有 facts、constraints、alternatives、decision、counterexamples、verification、review_findings 与 resolution 记录具体证据。不改变状态 schema，也不要求旧记录迁移。见[核心流程与扩展点指南](core-flows.zh-CN.md)。

## 质疑和反证的处理

重要结论先说能支持到什么范围，再给最能区分两个解释的证据。用户追问时先回答问题。接受偏好不必夸大它的技术收益。用户补充了影响设计的事实或指出了错误时，记录变更前提、受影响的结论和复验范围。见 [场景验收](scenarios.zh-CN.md)。
