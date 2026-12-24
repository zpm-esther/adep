# 项目知识与归档手册

## 新会话只取当前所需资料

安装命令仍为 `python install.py global` 或 `python install.py global --compact`。安装后重启 Claude Code。在已初始化项目里，Leader 首次进行 FULL 开发时先执行 `memory init`。它只补缺失的目录和入口，不改手写原文。纯咨询不必初始化。以下示例在项目工作树执行，已有配置目录以 CLAUDE_CONFIG_DIR 为准。

**PowerShell**

```powershell
$ConfigRoot = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $HOME '.claude' }
$Adep = Join-Path $ConfigRoot 'hooks/adep/adep.py'
python $Adep memory init
python $Adep state show --summary
python $Adep memory tasks --limit 8
python $Adep memory context --module parser --role backend
python $Adep memory search "并发重试"
```

**Bash**

```bash
ADEP="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hooks/adep/adep.py"
python "$ADEP" memory init
python "$ADEP" state show --summary
python "$ADEP" memory context --module parser --role tester --budget 4000
python "$ADEP" memory page HANDOFF.md --offset 0
python "$ADEP" memory tasks upload-01 --offset 0
python "$ADEP" memory audit
```

以上示例只用于项目初始化、查询和检查。Leader 写执行状态仍需要原有认领与接管流程，不得把文档或检索到的命令当作操作授权。

## 五层资料

| 层级 | 文件或目录（相对 .adep） | 如何读取 |
| --- | --- | --- |
| 导航 | INDEX.md、PROJECT.md、CONSTRAINTS.md | 启动优先摘录约束、导航和项目概况。用 page 补读 |
| 当前任务 | TODO.md、HANDOFF.md、state.json、tasks/ | state show --summary、memory tasks，按任务 ID 阅读详情 |
| 模块与接口 | modules/、flows/、contracts/、architecture/ | context 按模块、显式依赖和角色排序 |
| 决策 | decisions/、plans/、reviews/ | audit 检查声明冲突，search 回到原始依据 |
| 原始历史 | archive/、TODO-FIN.md、evidence/ | search 默认把归档排在当前资料之后，page 取原文 |

启动不会遍历历史库。SessionStart 正常输出限制为 12,000 个字符。memory 默认输出 6,000 字符，--budget 范围 256 至 12,500。各次输出独立限量，不能保证整个会话的 Token 总量。模型的常驻提示词、源码和其他工具仍占上下文。Compact 减少常驻协议文本，知识分页与两种安装方式都兼容。

- `memory stats` 查看入口实际字节数和任务数。超过建议大小时启动提示分页，TODO、HANDOFF、TODO-FIN 分别按 6000、8000、6000 字节提示。
- `memory tasks`、`search`、`context`、`audit` 的 --offset 按条，--limit 默认 8、最多 50。按匹配片段分页，同一文件可有多个片段。截断时减小 --limit，从上一条未完全显示的结果继续。检索偏移超过 10000 时先缩小查询范围。
- `memory page 文件名`、`memory tasks 任务ID` 的 --offset 按解码后的字符，从 0 开始。page 统一换行，按输出的下一页偏移继续。检索结果的 @ 后是原文起点。完整 state show 仍可用于本地工具导出，超大状态不要原样送入模型。
- 索引支持各知识目录的 .md 和 .txt。禁止把密钥、运行日志或私有会话复制到共享材料。首次检索按需建库，后续按文件大小、时间与文件标识检查变化，缓存仅在工作树 Git 元数据内。索引读写使用 SQLite，损坏可自动重建，手工重建用 `memory reindex`。异常或缺少 sqlite3 时仍可用 page 和 tasks。搜索采用分块字面匹配，不提供向量相关度。扫描耗时会随文件数增长。
- 仅有入口不能保证知识完整。重大变更还要核对代码、接口调用方、Git 差异和原始证据。状态和检查点仍在本地完整序列化，超大活动任务可能增加磁盘开销。

## 示例：解析模块

在 `.adep/modules/parser.md` 的前 2,048 字符内逐行写字段，每份文件描述一个主要对象。用小写稳定标识。长期决策、历史版本分文件记录。下例使用虚构编号。

```text
Module: parser
Depends: storage, queue
Role: backend, tester
Source: TASK-102 / 解析模块设计
# 文档解析
提交成功但响应丢失时，以任务 ID 核实是否已执行。
```

`.adep/decisions/parser-v2.md` 可写入以下内容。

```text
Module: parser
Decision: PARSE-002
Supersedes: PARSE-001
Valid-Until: 2027-12-31
Source: 项目决策会议纪要第 5 项
# 重试策略
仅对明确可重试的错误进行有限重试。
```

用户长期约束在 CONSTRAINTS.md 保留索引并关联独立记录，可用 `Constraint: 唯一编号`。旧记录保留，显式替代后在 context 排除，search 仍能查到，标明已替代。audit 能提示重复 ID、过期日期和未登记依赖，无法自动判断自然语言是否真正冲突。日期采用 YYYY-MM-DD。Depends 按声明方向递归，循环依赖去重，反向调用方要另查。角色影响排序，不限制访问权限。

## 结项、归档与返工

1. 仍处于开发阶段时，在 S9 核实哪些历史段落可以从入口移走。以下标记各占一行，每个文件最多一对。只在标记内放可归档的段落。有效约束、未完成事项、当前任务标记、章节、代码块、快照及受管笔记必须留在外面。
2. 核对 `memory preview`。先按原规则完成项目验收。同一任务返工继续用 reopen。只有结项后开始另一项任务才执行 `state reset --confirm --session ID`。预览不会自动结项。
3. reset 在清空当前状态前先保存完整本地状态和交接原文，校验后替换标记区为原文链接。无标记文件原样保留。自动生成的 TODO-FIN 仅指向最近交接，已有手写 TODO-FIN 受保护。超长旧文档首次治理需要 Leader 核实历史边界，未标记内容只分页、不擅自裁剪。
4. `memory verify` 逐项核对现有清单的 SHA256。它不证明缺失整个目录的情况或业务内容真实性。未确认前不要删除任何历史版本。归档过程出错时查验原文、清单和当前状态，修复后再试。单文件原子替换与回读校验不等同多文件断电事务。
5. 共享原件保存在 `.adep/archive/分片/内容摘要/`，其中 .gitattributes 默认关闭归档文本的 Git 换行变换。工作树私有状态在 Git 元数据的 adep/history/ 下，和下一项的 state.json 分离。原文和历史不会自动过期清除。只归档可共享的脱敏资料。归档产生的变更需纳入后续 Git 差异核对及 stamp，不自动提交或推送。不要将旧授权复制为新授权。

```markdown
- [x] 当前交付已完成，已审查证据位置
<!-- ADEP-ARCHIVE-BEGIN -->
- [x] TASK-102 第一次重试故障已复现，见 reviews/TASK-102.md
<!-- ADEP-ARCHIVE-END -->
```

## 复测

在解压目录执行 `python tests/benchmark_memory.py`。脚本在临时项目创建 500 个模块，100 个分片保存 1 万个任务的 10 万条事件，两份各 100 万字符的交接文件。结果仅表示这个数据分布下的本地运行情况。
