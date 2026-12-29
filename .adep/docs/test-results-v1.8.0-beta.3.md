# ADEP v1.8.0-beta.3 验证记录

Linux x86_64，Python 3.12.16，Git 2.56.1。完整测试 **84/84 通过**，其中原 68 项全部保留，新增 16 项。另在 `core.autocrlf=true` 下重复执行 5 项，全部通过，未重复计入总数。

## 复验命令

```bash
python -m compileall -q install.py hooks tests
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p test_resume.py -v
```

| 范围 | 实际结果 |
| --- | --- |
| 原版回归 | 68 项通过。原 54 份角色文件、原测试和事件配置均保留 |
| 跨会话 | 新进程读取阶段、子任务与待核实实例。手动和自动压缩保存摘要。TaskCompleted 不代替验收。空闲会话不生成检查点 |
| 中断恢复 | 主状态损坏、丢失、检查点损坏、分支变化、工作树隔离、并发登记、非法更新、恢复后待复核均通过 |
| 增量交接 | 只修改指定笔记，重复同步无重复区块，人工编辑触发冲突。Git 改变行尾后仍可再次同步 |
| Windows 相关回归 | 修复 stamp 文本模式二次转换问题。使用真实 CRLF、LF、带和不带 BOM 的字节样本，重复 stamp 和 sync，校验无多余回车。旧双回车样本修复通过 |
| 升级演练 | 先安装 beta.2，构造 L3/S6 活动任务，再升级。核对主状态、原生 Hook、两份交接及配置，登记新笔记，模拟压缩和新会话读取，再验收、提交并推送到临时本地裸仓库，核对远程对象 ID。完整和按需入口均可安装 |

开启 Git 行尾转换后另跑了 `test_document_examples_do_not_count_as_evidence`、`test_stamp_and_sync_preserve_exact_newlines`、`test_sync_survives_git_line_conversion`、`test_repair_doubled_cr_in_stamp` 和 `test_first_push_and_update`。

未在 Windows、macOS 或真实 Claude Code 客户端运行。事件由模拟载荷触发，未验证真实 Agent 存活查询、断电期间磁盘持久性或全聊天历史还原。检查点只覆盖成功登记并写入的内容。

[恢复操作手册](resume.zh-CN.md) · [beta.2 原测试记录](test-results-v1.8.0-beta.2.md)
