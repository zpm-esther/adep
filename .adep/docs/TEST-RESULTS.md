# ADEP v1.9.0-beta.4 验证记录

2026-12-29。Linux x86_64，Git 2.56.1。使用隔离配置、临时仓库、Git 工作树、本地裸远程和模拟 Claude Code 事件。

| 核对项 | 结果 |
| --- | --- |
| Python 3.12.16 | 174/174 通过 |
| Python 3.13.5，Git core.autocrlf=true | 174/174 通过 |
| beta.3 兼容 | 原 152 项测试仅调整迁移路径，新增 22 项。原 124 个文件逐个核对保留或迁移。54 个角色和 9 类 Hook 配置保持原样 |
| 升级 | 在中文含空格路径从 beta.3 活动任务 S6 升级到按需入口，认领并推进 S7，再切回完整入口。核对已有交接、用户配置、业务文档、原生 Hook、旧恢复材料、doctor 和零安装备份 |
| 兼容性限制 | Python 3.10 仅做语法检查。未在原生 Windows、macOS、真实 Claude Code 或远端 CI 上验证 |

## 上下文对照

相同临时项目，10,001 个任务，含 11 个未验收任务。HANDOFF 有百万字符长段落，TODO 有 25,000 行已完成记录。测试位于 tests/test_progressive.py 的 test_new_and_compact_sessions_with_long_handoff。

| 观察值 | beta.3 | beta.4 |
| --- | ---: | ---: |
| 模拟 SessionStart 输出字符 | 4,200 | 1,119 |
| 阻塞任务 ID、解阻条件、风险、权限、下一步、未完成项六处标记 | 0/6 | 6/6 |
| 按需入口字符，固定同一协议路径 | 8,178 | 5,073 |
| 完整协议字符 | 50,342 | 51,018 |

按需入口的固定路径取 `/test/.claude/hooks/adep/CLAUDE.md`。实际长度随安装目录变化。字符数仅用于比较同一输入，无法据此推断总 Token、额度或实际模型行为。完整入口仍默认安装。大状态仍会完整解析和写入磁盘，归档原文不会自动淘汰。

另运行 tests/benchmark_memory.py。500 个模块、10 万条历史事件、两份各 100 万字符的入口，启动输出 2,173 字符。按模块检索和历史检索命中目标。当前层查询跳过历史，低预算翻页保留游标，状态版本变化时拒绝沿用过期任务偏移。

## 复验

在解压后的 adep 目录运行。

```bash
python -m unittest discover -s tests -v
python tests/benchmark_memory.py
```

另有旧版时执行 `python tests/check_upgrade.py 旧版解压目录/adep`。检查完整协议顺序、短入口引用的原文、旧测试及路径映射。旧交接原件见 [上一版交接](history/beta3-1.9-HANDOFF.md) 和 [上一版任务](history/beta3-1.9-TODO.md)，旧报告见 [beta.3 验证](test-results-v1.9.0-beta.3.md)。
