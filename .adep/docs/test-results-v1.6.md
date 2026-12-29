# ADEP v1.6.0-beta.1 — 实际测试记录

## 本版实际验证（2026-12-17）

- 基线：`ADEP-v1.5.0-beta.1.zip`，原有 59 文件均保留；CLAUDE.md 逐行比对，除版本标题外无旧规则删除，30 个原角色提示词无旧行删除。Hooks、settings.json、3 个模板、CI 逐字节一致。安装器仅扩展固定角色清单。
- Linux / Python 3.13.5 / Git 2.47.3：40 个不同自动化用例全部通过（29 个原门禁用例、8 个原角色安装用例、3 个新增职责治理用例）。整批回归首次触及工具时限，随后 29 个用例逐项运行，每项记录真实退出码，全部为 0。门禁测试使用实际本地 Git 仓库及裸远程；Claude Code 生命周期为模拟 JSON 输入。
- 另实际使用旧版 ZIP 全局安装，再用本版覆盖升级，54 个角色部署并自检成功，30 个旧角色备份全部存在。新增职责测试在实现前失败，实现后通过。
- 54 个角色 YAML 经 PyYAML 实际解析；Python 编译、settings JSON、README/docs 相对链接检查通过。发布工具不依赖 PyYAML。
- 无真实 Claude Code 客户端、Windows/macOS、Agent Teams、Superpowers、浏览器及设备的端到端测试。角色规则和职责覆盖由提示词驱动，不是新增的程序化语义门禁。工具白名单不是操作系统沙箱，外部设计/浏览器/生产服务未捆绑。正式生产使用前应完成隔离仓库的实际角色调用、权限与 Worktree 核对及 CI 矩阵，并按项目实际平台/工具进行验收。保留 beta 标识。

## 复现命令

```bash
python -m compileall -q install.py hooks tests
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p test_agents.py -v
python -m unittest discover -s tests -p test_team_governance.py -v
```

## 本版 29 项逐项回归原始输出

```text
test_actual_non_head_ref (test_adep.GateTests.test_actual_non_head_ref)
原生门禁读取实际引用，而不是误检当前 HEAD。 ... ok

----------------------------------------------------------------------
Ran 1 test in 4.392s

OK

EXIT=0

test_bom_and_unicode_input (test_adep.GateTests.test_bom_and_unicode_input)
UTF-8 BOM 与长中文、特殊字符输入不应产生假门禁错误。 ... ok

----------------------------------------------------------------------
Ran 1 test in 3.533s

OK

EXIT=0

test_config_event_hint (test_adep.GateTests.test_config_event_hint)
每个 Hook 显式传入事件名，避免输入损坏时无法识别提醒型事件。 ... ok

----------------------------------------------------------------------
Ran 1 test in 3.846s

OK

EXIT=0

test_design_gate_rejects_invalid (test_adep.GateTests.test_design_gate_rejects_invalid)
缺失事实、重复方案、占位审查或未解决重要问题均不得通过。 ... ok

----------------------------------------------------------------------
Ran 1 test in 8.388s

OK

EXIT=0

test_design_gate_required (test_adep.GateTests.test_design_gate_required)
L2/L3 未登记设计证据不能进入 S4–S9，失败不修改状态。 ... ok

----------------------------------------------------------------------
Ran 1 test in 8.417s

OK

EXIT=0

test_design_level_and_legacy (test_adep.GateTests.test_design_level_and_legacy)
新任务必须分级，L1 可快速通过；旧活动状态保留但新任务须登记。 ... ok

----------------------------------------------------------------------
Ran 1 test in 7.361s

OK

EXIT=0

test_design_old_idle_migration_and_no_downgrade (test_adep.GateTests.test_design_old_idle_migration_and_no_downgrade)
旧空闲状态开始新任务须分级；活动任务不得降低等级。 ... ok

----------------------------------------------------------------------
Ran 1 test in 6.357s

OK

EXIT=0

test_design_recovery_requires_recheck (test_adep.GateTests.test_design_recovery_requires_recheck)
从旧备份恢复后不得直接复用设计通过记录继续正式实现。 ... ok

----------------------------------------------------------------------
Ran 1 test in 6.351s

OK

EXIT=0

test_design_rollback_invalidates (test_adep.GateTests.test_design_rollback_invalidates)
回退需求或设计时自动废止旧记录，不能复用失效的审查。 ... ok

----------------------------------------------------------------------
Ran 1 test in 9.066s

OK

EXIT=0

test_design_stop_and_advisory (test_adep.GateTests.test_design_stop_and_advisory)
结构化记录缺失时不能完整交付，编辑后仍是提醒而非阻断。 ... ok

----------------------------------------------------------------------
Ran 1 test in 4.899s

OK

EXIT=0

test_dirty_docs (test_adep.GateTests.test_dirty_docs)
工作区交接修改未提交时拒绝推送。 ... ok

----------------------------------------------------------------------
Ran 1 test in 3.281s

OK

EXIT=0

test_first_push_and_update (test_adep.GateTests.test_first_push_and_update)
首次无 upstream 推送及后续完整交接推送成功。 ... ok

----------------------------------------------------------------------
Ran 1 test in 5.739s

OK

EXIT=0

test_foreign_hook_preserved (test_adep.GateTests.test_foreign_hook_preserved)
第三方门禁冲突时不覆盖，不创建项目模板。 ... ok

----------------------------------------------------------------------
Ran 1 test in 3.140s

OK

EXIT=0

test_global_installer_bootstrap (test_adep.GateTests.test_global_installer_bootstrap)
全局安装后不依赖解压目录，Leader 可初始化任意新仓库。 ... ok

----------------------------------------------------------------------
Ran 1 test in 5.736s

OK

EXIT=0

test_global_rules_backup (test_adep.GateTests.test_global_rules_backup)
安装协议时保留原全局规则备份，重复安装不丢失备份。 ... ok

----------------------------------------------------------------------
Ran 1 test in 3.262s

OK

EXIT=0

test_install_merge_idempotent (test_adep.GateTests.test_install_merge_idempotent)
重复安装不产生重复 Hook，也不删除无关配置。 ... ok

----------------------------------------------------------------------
Ran 1 test in 3.281s

OK

EXIT=0

test_invalid_state_advisory_and_strict (test_adep.GateTests.test_invalid_state_advisory_and_strict)
坏状态不冒充规则违规，编辑后提示、任务验收仍拒绝；不静默重置。 ... ok

----------------------------------------------------------------------
Ran 1 test in 5.059s

OK

EXIT=0

test_malformed_hook_input (test_adep.GateTests.test_malformed_hook_input)
长输入损坏时根据配置事件分类，提醒不冒充通过，推送前仍阻断。 ... ok

----------------------------------------------------------------------
Ran 1 test in 6.112s

OK

EXIT=0

test_new_branch_without_update (test_adep.GateTests.test_new_branch_without_update)
新分支最后提交没有更新交接时拒绝，即使没有 upstream。 ... ok

----------------------------------------------------------------------
Ran 1 test in 6.098s

OK

EXIT=0

test_placeholder (test_adep.GateTests.test_placeholder)
模板占位符不能用于打快照。 ... ok

----------------------------------------------------------------------
Ran 1 test in 3.278s

OK

EXIT=0

test_pretool (test_adep.GateTests.test_pretool)
检查独立 push、git.exe、复合命令、跳过 Hook 及普通 Bash。 ... ok

----------------------------------------------------------------------
Ran 1 test in 8.153s

OK

EXIT=0

test_repair_without_backup (test_adep.GateTests.test_repair_without_backup)
旧版没有备份时，必须显式按交接重建，原件保留并标记阻塞。 ... ok

----------------------------------------------------------------------
Ran 1 test in 6.558s

OK

EXIT=0

test_session_and_compact (test_adep.GateTests.test_session_and_compact)
读取交接、手动压缩阻断和自动压缩保留恢复指令。 ... ok

----------------------------------------------------------------------
Ran 1 test in 5.233s

OK

EXIT=0

test_stale_after_commit (test_adep.GateTests.test_stale_after_commit)
交接之后再提交代码，原生 Git 和 Claude 均拒绝。 ... ok

----------------------------------------------------------------------
Ran 1 test in 5.988s

OK

EXIT=0

test_state_cli_concurrent_updates (test_adep.GateTests.test_state_cli_concurrent_updates)
多个进程同时登记不同任务，不丢失更新或产生半截 JSON。 ... ok

----------------------------------------------------------------------
Ran 1 test in 8.284s

OK

EXIT=0

test_state_recovery (test_adep.GateTests.test_state_recovery)
保留损坏原件，显式恢复有效备份并标记阻塞，不伪造完成。 ... ok

----------------------------------------------------------------------
Ran 1 test in 8.144s

OK

EXIT=0

test_stop_and_posttool (test_adep.GateTests.test_stop_and_posttool)
Leader 未完成阻断，等待确认放行，S9 验收后通过，修改后给出提示。 ... ok

----------------------------------------------------------------------
Ran 1 test in 5.445s

OK

EXIT=0

test_task_and_agents (test_adep.GateTests.test_task_and_agents)
登记任务无证据时阻断，有证据后通过；未登记调查 Agent 放行。 ... ok

----------------------------------------------------------------------
Ran 1 test in 8.139s

OK

EXIT=0

test_worktree_bootstrap (test_adep.GateTests.test_worktree_bootstrap)
共享原生 Hook，工作树各自初始化独立状态。 ... ok

----------------------------------------------------------------------
Ran 1 test in 4.383s

OK

EXIT=0
```

## 本版角色与团队测试

8 个角色测试均通过：同名别名冲突、保留第三方配置与幂等、已安装初始化工具与角色自检、管理角色升级备份、缺少源角色预检、角色目录与权限、符号链接保护、未管理同名冲突。3 个团队治理测试均通过：关键权限分离、54 个专业职责契约、职责路由与界面生命周期。具体可复现代码在 `tests/test_agents.py` 和 `tests/test_team_governance.py`。

---

## 历史版本测试记录（以下为旧版记录，不作为本版独立验收）

# ADEP v1.5.0-beta.1 — 实际测试记录

## 本版实际验证（2026-12-17）

- 基线：`ADEP-v1.4.0-beta.1.zip`。27 个旧文件全部保留。CLAUDE.md 逐行对比：仅第一行版本号替换，其余全为新增；角色作用域明确此前全局职责的适用对象，不削弱工程纪律。
- `hooks/adep.py`、`settings.json`、全部原模板、GitHub CI 与 v1.4 逐字节一致。安装器新增角色完整性检查、部署、碰撞预检、原子写入与自检；原 Git 初始化/推送门禁没有修改。原测试仅修正此前仍硬编码 v1.3 的规则标题断言为 v1.5。
- Linux / Python 3.13.5 / Git 2.47.3：**37 个不同用例全部通过（29 旧版回归 + 8 新版测试）**。首批旧用例运行触及执行时限；已完成的 15 项通过，剩余 14 项分别分批重跑并全部通过。没有把超时中的用例当作通过。各旧用例在独立临时仓库执行，真实本地 Git 推送；Claude Code Hook 输入为模拟 JSON。
- 30 个原生角色文件逐一核对工具类别、描述、名称、隔离和角色边界；使用 PyYAML 实际解析全部 frontmatter 通过（发布包运行不依赖 PyYAML）。Python 编译、JSON 解析与 ZIP 完整性检查通过。
- 无真实 Claude Code 可执行程序，未进行原生子 Agent 调用、真实宿主权限、Windows/macOS 或 Agent Teams/Superpowers 端到端测试。原生白名单不能约束 Bash 的全部文件/网络能力，提示词不能证明真实委派或技术结论正确；本版为完整公开测试发布，不是已认证生产安全边界。投产前在隔离项目运行 docs/agents.zh-CN.md 的宿主冒烟测试及 CI 矩阵。

## 复现

```bash
python -m compileall -q install.py hooks tests
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p test_agents.py -v
# 单用例排查/分批时：
python -m unittest discover -s tests -p test_adep.py -k test_first_push_and_update -v
```

## 新增 8 项测试实际输出

```text
test_alias_collision (test_agents.RoleTests.test_alias_collision)
同一角色用其他文件名声明时仍拒绝覆盖或重复加载。 ... ok
test_install_preserves_foreign_and_is_idempotent (test_agents.RoleTests.test_install_preserves_foreign_and_is_idempotent)
保留用户角色与配置；重复安装不重复备份未变动角色。 ... ok
test_installed_initializer_and_role_check (test_agents.RoleTests.test_installed_initializer_and_role_check)
安装后的工具不依赖发布目录；保留用户 CLAUDE 选项仍部署角色。 ... ok
test_managed_upgrade_backup_and_check (test_agents.RoleTests.test_managed_upgrade_backup_and_check)
修改已管理角色后自检失败，升级备份并恢复分发版本。 ... ok
test_missing_source_preflight (test_agents.RoleTests.test_missing_source_preflight)
缺少任一角色时安装失败，不写入全局配置。 ... ok
test_role_catalogue_and_permissions (test_agents.RoleTests.test_role_catalogue_and_permissions)
逐角色核对原生字段、工具白名单、隔离和独立职责。 ... ok
test_role_symlink_protection (test_agents.RoleTests.test_role_symlink_protection)
不跟随用户级角色符号链接写入外部文件。 ... ok
test_unmanaged_collision_rejected_before_global_changes (test_agents.RoleTests.test_unmanaged_collision_rejected_before_global_changes)
第三方同名文件不能被覆盖，原 settings 和 CLAUDE 不变。 ... ok

----------------------------------------------------------------------
Ran 8 tests in 9.931s

OK
```

## 原 29 项回归实际输出（分批）

```text
test_placeholder EXIT 0 
test_placeholder (test_adep.GateTests.test_placeholder)
模板占位符不能用于打快照。 ... ok

----------------------------------------------------------------------
Ran 1 test in 7.278s

OK

test_dirty_docs EXIT 0 
test_dirty_docs (test_adep.GateTests.test_dirty_docs)
工作区交接修改未提交时拒绝推送。 ... ok

----------------------------------------------------------------------
Ran 1 test in 8.205s

OK

test_actual_non_head_ref EXIT 0 
test_actual_non_head_ref (test_adep.GateTests.test_actual_non_head_ref)
原生门禁读取实际引用，而不是误检当前 HEAD。 ... ok

----------------------------------------------------------------------
Ran 1 test in 11.344s

OK

test_first_push_and_update EXIT 0 
test_first_push_and_update (test_adep.GateTests.test_first_push_and_update)
首次无 upstream 推送及后续完整交接推送成功。 ... ok

----------------------------------------------------------------------
Ran 1 test in 11.743s

OK

test_session_and_compact EXIT 0 
test_session_and_compact (test_adep.GateTests.test_session_and_compact)
读取交接、手动压缩阻断和自动压缩保留恢复指令。 ... ok

----------------------------------------------------------------------
Ran 1 test in 12.027s

OK

test_stale_after_commit EXIT 0 
test_stale_after_commit (test_adep.GateTests.test_stale_after_commit)
交接之后再提交代码，原生 Git 和 Claude 均拒绝。 ... ok

----------------------------------------------------------------------
Ran 1 test in 14.203s

OK

test_new_branch_without_update EXIT 0 
test_new_branch_without_update (test_adep.GateTests.test_new_branch_without_update)
新分支最后提交没有更新交接时拒绝，即使没有 upstream。 ... ok

----------------------------------------------------------------------
Ran 1 test in 15.259s

OK

test_pretool EXIT 0 
test_pretool (test_adep.GateTests.test_pretool)
检查独立 push、git.exe、复合命令、跳过 Hook 及普通 Bash。 ... ok

----------------------------------------------------------------------
Ran 1 test in 20.528s

OK

test_global_rules_backup EXIT 0 
test_global_rules_backup (test_adep.GateTests.test_global_rules_backup)
安装协议时保留原全局规则备份，重复安装不丢失备份。 ... ok

----------------------------------------------------------------------
Ran 1 test in 6.625s

OK

test_foreign_hook_preserved EXIT 0 
test_foreign_hook_preserved (test_adep.GateTests.test_foreign_hook_preserved)
第三方门禁冲突时不覆盖，不创建项目模板。 ... ok

----------------------------------------------------------------------
Ran 1 test in 9.427s

OK

test_worktree_bootstrap EXIT 0 
test_worktree_bootstrap (test_adep.GateTests.test_worktree_bootstrap)
共享原生 Hook，工作树各自初始化独立状态。 ... ok

----------------------------------------------------------------------
Ran 1 test in 10.188s

OK

test_stop_and_posttool EXIT 0 
test_stop_and_posttool (test_adep.GateTests.test_stop_and_posttool)
Leader 未完成阻断，等待确认放行，S9 验收后通过，修改后给出提示。 ... ok

----------------------------------------------------------------------
Ran 1 test in 16.070s

OK

test_install_merge_idempotent EXIT 0 
test_install_merge_idempotent (test_adep.GateTests.test_install_merge_idempotent)
重复安装不产生重复 Hook，也不删除无关配置。 ... ok

----------------------------------------------------------------------
Ran 1 test in 9.589s

OK

test_global_installer_bootstrap EXIT 0 
test_global_installer_bootstrap (test_adep.GateTests.test_global_installer_bootstrap)
全局安装后不依赖解压目录，Leader 可初始化任意新仓库。 ... ok

----------------------------------------------------------------------
Ran 1 test in 16.159s

OK

test_task_and_agents EXIT 0 
test_task_and_agents (test_adep.GateTests.test_task_and_agents)
登记任务无证据时阻断，有证据后通过；未登记调查 Agent 放行。 ... ok

----------------------------------------------------------------------
Ran 1 test in 20.884s

OK

test_bom_and_unicode_input EXIT 0 
test_bom_and_unicode_input (test_adep.GateTests.test_bom_and_unicode_input)
UTF-8 BOM 与长中文、特殊字符输入不应产生假门禁错误。 ... ok

----------------------------------------------------------------------
Ran 1 test in 6.704s

OK

test_config_event_hint EXIT 0 
test_config_event_hint (test_adep.GateTests.test_config_event_hint)
每个 Hook 显式传入事件名，避免输入损坏时无法识别提醒型事件。 ... ok

----------------------------------------------------------------------
Ran 1 test in 7.995s

OK

test_repair_without_backup EXIT 0 
test_repair_without_backup (test_adep.GateTests.test_repair_without_backup)
旧版没有备份时，必须显式按交接重建，原件保留并标记阻塞。 ... ok

----------------------------------------------------------------------
Ran 1 test in 11.305s

OK

test_invalid_state_advisory_and_strict EXIT 0 
test_invalid_state_advisory_and_strict (test_adep.GateTests.test_invalid_state_advisory_and_strict)
坏状态不冒充规则违规，编辑后提示、任务验收仍拒绝；不静默重置。 ... ok

----------------------------------------------------------------------
Ran 1 test in 11.851s

OK

test_state_recovery EXIT 0 
test_state_recovery (test_adep.GateTests.test_state_recovery)
保留损坏原件，显式恢复有效备份并标记阻塞，不伪造完成。 ... ok

----------------------------------------------------------------------
Ran 1 test in 12.939s

OK

test_state_cli_concurrent_updates EXIT 0 
test_state_cli_concurrent_updates (test_adep.GateTests.test_state_cli_concurrent_updates)
多个进程同时登记不同任务，不丢失更新或产生半截 JSON。 ... ok

----------------------------------------------------------------------
Ran 1 test in 14.274s

OK

test_malformed_hook_input EXIT 0 
test_malformed_hook_input (test_adep.GateTests.test_malformed_hook_input)
长输入损坏时根据配置事件分类，提醒不冒充通过，推送前仍阻断。 ... ok

----------------------------------------------------------------------
Ran 1 test in 13.776s

OK

test_design_stop_and_advisory EXIT 0 
test_design_stop_and_advisory (test_adep.GateTests.test_design_stop_and_advisory)
结构化记录缺失时不能完整交付，编辑后仍是提醒而非阻断。 ... ok

----------------------------------------------------------------------
Ran 1 test in 9.159s

OK

test_design_old_idle_migration_and_no_downgrade EXIT 0 
test_design_old_idle_migration_and_no_downgrade (test_adep.GateTests.test_design_old_idle_migration_and_no_downgrade)
旧空闲状态开始新任务须分级；活动任务不得降低等级。 ... ok

----------------------------------------------------------------------
Ran 1 test in 12.717s

OK

test_design_recovery_requires_recheck EXIT 0 
test_design_recovery_requires_recheck (test_adep.GateTests.test_design_recovery_requires_recheck)
从旧备份恢复后不得直接复用设计通过记录继续正式实现。 ... ok

----------------------------------------------------------------------
Ran 1 test in 15.202s

OK

test_design_level_and_legacy EXIT 0 
test_design_level_and_legacy (test_adep.GateTests.test_design_level_and_legacy)
新任务必须分级，L1 可快速通过；旧活动状态保留但新任务须登记。 ... ok

----------------------------------------------------------------------
Ran 1 test in 16.575s

OK

test_design_rollback_invalidates EXIT 0 
test_design_rollback_invalidates (test_adep.GateTests.test_design_rollback_invalidates)
回退需求或设计时自动废止旧记录，不能复用失效的审查。 ... ok

----------------------------------------------------------------------
Ran 1 test in 16.851s

OK

test_design_gate_required EXIT 0 
test_design_gate_required (test_adep.GateTests.test_design_gate_required)
L2/L3 未登记设计证据不能进入 S4–S9，失败不修改状态。 ... ok

----------------------------------------------------------------------
Ran 1 test in 16.311s

OK

test_design_gate_rejects_invalid EXIT 0 
test_design_gate_rejects_invalid (test_adep.GateTests.test_design_gate_rejects_invalid)
缺失事实、重复方案、占位审查或未解决重要问题均不得通过。 ... ok

----------------------------------------------------------------------
Ran 1 test in 16.823s

OK

```

---

以下为 v1.4 及更早版本历史证据，非本版新测试结果。

# ADEP v1.4.0-beta.1 — 验证记录

## 本次实际验证（2026-12-16）

- 基线：`ADEP-v1.3.0-beta.1.zip`，26 个文件全部保留；新增架构指南 1 个文件。原有规则逐行比较仅标题版本号替换，其余为插入（新增 98 行）。
- 运行逻辑：以下核心文件及其他未改动文件经逐字节比较完全一致；Python 编译、settings.json 与状态模板 JSON 解析通过。未新增运行时 Hook 或状态字段。
- 回归命令：`python -m unittest discover -s tests -v`，Linux / Python 3.13.5 / Git 2.47.3。5 项已完成并通过；第 6 项执行过程中触及工具时限，未得到结果。剩余 24 项不能计作本版通过。以下保留实际输出及 v1.3 历史报告，历史 29 项通过不等于本版全量重跑。
- 未在真实 Claude Code、Windows/macOS 或多 Agent 宿主验证新增提示词执行效果；新增架构规范由 Leader 执行，不是专用程序化语义门禁。

| 核心文件 | SHA256（与 v1.3 相同） | 结果 |
| --- | --- | --- |
| `hooks/adep.py` | `1e970a43c70fcc8dbc1caa91256318b1ebad22b530651bdaca3974d0a2aa3546` | 相同 |
| `install.py` | `c807bd08ec548da33eef52f513b85a16aadfc0c3776ebcfc5edf063e9b4d03f7` | 相同 |
| `settings.json` | `1ae982330f47484aad40c463973dd09c95252dfd2041817f965c1af45fe8980f` | 相同 |
| `templates/TODO.md` | `2731dea52810bf5025c584ffc95f6f58f5fd251e923dfa7aab1b2b4783d51d83` | 相同 |
| `templates/HANDOFF.md` | `4c67cfe2712f6e4abb9eab0ff893b0d0536a749c03fa529ecd5a5943caa29c01` | 相同 |
| `templates/state.json` | `157646db7c24741996f3a6837223e6a93753c3cbee5086d48fa2d1d6a7458643` | 相同 |
| `tests/test_adep.py` | `a27c65b00a661e25fcfa9002c269e391acc19a73f90e602909a8097e1ba5186e` | 相同 |
| `.github/workflows/ci.yml` | `e87728876d7bb576ddb3c57990217cdd020d0bb42f362d402100357f50b2a471` | 相同 |

```text
test_actual_non_head_ref (test_adep.GateTests.test_actual_non_head_ref)
原生门禁读取实际引用，而不是误检当前 HEAD。 ... ok
test_bom_and_unicode_input (test_adep.GateTests.test_bom_and_unicode_input)
UTF-8 BOM 与长中文、特殊字符输入不应产生假门禁错误。 ... ok
test_config_event_hint (test_adep.GateTests.test_config_event_hint)
每个 Hook 显式传入事件名，避免输入损坏时无法识别提醒型事件。 ... ok
test_design_gate_rejects_invalid (test_adep.GateTests.test_design_gate_rejects_invalid)
缺失事实、重复方案、占位审查或未解决重要问题均不得通过。 ... ok
test_design_gate_required (test_adep.GateTests.test_design_gate_required)
L2/L3 未登记设计证据不能进入 S4–S9，失败不修改状态。 ... ok
test_design_level_and_legacy (test_adep.GateTests.test_design_level_and_legacy)
新任务必须分级，L1 可快速通过；旧活动状态保留但新任务须登记。 ...
[执行时限终止；无最终测试汇总]
```

## v1.3 历史测试记录（非本次重跑）

# ADEP v1.3.0-beta.1 — 实际测试记录

- 环境：Linux / Python 3.13.5 / Git 2.47.3。
- 结果：29 个不同测试用例全部通过（22 个原有回归用例、7 个新增用例）。逐用例在独立临时仓库执行，分批并行；不访问网络，不写用户仓库。Claude Code 事件为模拟输入。
- 复现：`python -m unittest discover -s tests -v`。本次以 `python -m unittest discover -s tests -p test_adep.py -k <用例名> -v` 分别运行，避免长任务整体超时。
- RED：新增设计门禁用例在 v1.2 实现上运行失败（不接受 level 字段），随后实现设计记录校验，新增用例通过。
- 测试期间进一步补强旧版空闲状态迁移；再次执行 6 个直接受该调整影响的设计用例，均通过。记录以下最新结果；其他已通过用例的证据保留，未声称最终字节版本完整串行重跑。
- 源码核对：settings.json、install.py 与 v1.2 逐字节一致；原有 23 个顶层函数 AST 一致，3 个函数更新（validate_state、state_cli、lifecycle），新增 2 个设计校验函数。Git/交接/快照及任务证据核心校验未修改。
- Python 编译检查通过；文档相对链接检查通过。
- 限制：未在真实 Claude Code、Windows/macOS 或 Superpowers 环境验证。结构检查不能证明分析质量、证据真实性、真实代理调用或强制每次编辑。Worktree 规则由提示词约束，未新增专门的工具拦截。旧活动状态兼容迁移，不自动重置。

## 逐用例实际输出

### test_actual_non_head_ref

```text
test_actual_non_head_ref (test_adep.GateTests.test_actual_non_head_ref)
原生门禁读取实际引用，而不是误检当前 HEAD。 ... ok

----------------------------------------------------------------------
Ran 1 test in 38.961s

OK
```

### test_bom_and_unicode_input

```text
test_bom_and_unicode_input (test_adep.GateTests.test_bom_and_unicode_input)
UTF-8 BOM 与长中文、特殊字符输入不应产生假门禁错误。 ... ok

----------------------------------------------------------------------
Ran 1 test in 32.229s

OK
```

### test_config_event_hint

```text
test_config_event_hint (test_adep.GateTests.test_config_event_hint)
每个 Hook 显式传入事件名，避免输入损坏时无法识别提醒型事件。 ... ok

----------------------------------------------------------------------
Ran 1 test in 34.641s

OK
```

### test_design_gate_rejects_invalid

```text
test_design_gate_rejects_invalid (test_adep.GateTests.test_design_gate_rejects_invalid)
缺失事实、重复方案、占位审查或未解决重要问题均不得通过。 ... ok

----------------------------------------------------------------------
Ran 1 test in 71.192s

OK
```

### test_design_gate_required

```text
test_design_gate_required (test_adep.GateTests.test_design_gate_required)
L2/L3 未登记设计证据不能进入 S4–S9，失败不修改状态。 ... ok

----------------------------------------------------------------------
Ran 1 test in 87.577s

OK
```

### test_design_level_and_legacy

```text
test_design_level_and_legacy (test_adep.GateTests.test_design_level_and_legacy)
新任务必须分级，L1 可快速通过；旧活动状态保留但新任务须登记。 ... ok

----------------------------------------------------------------------
Ran 1 test in 74.613s

OK
```

### test_design_old_idle_migration_and_no_downgrade

```text
test_design_old_idle_migration_and_no_downgrade (test_adep.GateTests.test_design_old_idle_migration_and_no_downgrade)
旧空闲状态开始新任务须分级；活动任务不得降低等级。 ... ok

----------------------------------------------------------------------
Ran 1 test in 69.456s

OK
```

### test_design_recovery_requires_recheck

```text
test_design_recovery_requires_recheck (test_adep.GateTests.test_design_recovery_requires_recheck)
从旧备份恢复后不得直接复用设计通过记录继续正式实现。 ... ok

----------------------------------------------------------------------
Ran 1 test in 64.730s

OK
```

### test_design_rollback_invalidates

```text
test_design_rollback_invalidates (test_adep.GateTests.test_design_rollback_invalidates)
回退需求或设计时自动废止旧记录，不能复用失效的审查。 ... ok

----------------------------------------------------------------------
Ran 1 test in 60.073s

OK
```

### test_design_stop_and_advisory

```text
test_design_stop_and_advisory (test_adep.GateTests.test_design_stop_and_advisory)
结构化记录缺失时不能完整交付，编辑后仍是提醒而非阻断。 ... ok

----------------------------------------------------------------------
Ran 1 test in 30.196s

OK
```

### test_dirty_docs

```text
test_dirty_docs (test_adep.GateTests.test_dirty_docs)
工作区交接修改未提交时拒绝推送。 ... ok

----------------------------------------------------------------------
Ran 1 test in 25.330s

OK
```

### test_first_push_and_update

```text
test_first_push_and_update (test_adep.GateTests.test_first_push_and_update)
首次无 upstream 推送及后续完整交接推送成功。 ... ok

----------------------------------------------------------------------
Ran 1 test in 37.982s

OK
```

### test_foreign_hook_preserved

```text
test_foreign_hook_preserved (test_adep.GateTests.test_foreign_hook_preserved)
第三方门禁冲突时不覆盖，不创建项目模板。 ... ok

----------------------------------------------------------------------
Ran 1 test in 23.977s

OK
```

### test_global_installer_bootstrap

```text
test_global_installer_bootstrap (test_adep.GateTests.test_global_installer_bootstrap)
全局安装后不依赖解压目录，Leader 可初始化任意新仓库。 ... ok

----------------------------------------------------------------------
Ran 1 test in 47.599s

OK
```

### test_global_rules_backup

```text
test_global_rules_backup (test_adep.GateTests.test_global_rules_backup)
安装协议时保留原全局规则备份，重复安装不丢失备份。 ... ok

----------------------------------------------------------------------
Ran 1 test in 28.033s

OK
```

### test_install_merge_idempotent

```text
test_install_merge_idempotent (test_adep.GateTests.test_install_merge_idempotent)
重复安装不产生重复 Hook，也不删除无关配置。 ... ok

----------------------------------------------------------------------
Ran 1 test in 22.995s

OK
```

### test_invalid_state_advisory_and_strict

```text
test_invalid_state_advisory_and_strict (test_adep.GateTests.test_invalid_state_advisory_and_strict)
坏状态不冒充规则违规，编辑后提示、任务验收仍拒绝；不静默重置。 ... ok

----------------------------------------------------------------------
Ran 1 test in 36.139s

OK
```

### test_malformed_hook_input

```text
test_malformed_hook_input (test_adep.GateTests.test_malformed_hook_input)
长输入损坏时根据配置事件分类，提醒不冒充通过，推送前仍阻断。 ... ok

----------------------------------------------------------------------
Ran 1 test in 50.670s

OK
```

### test_new_branch_without_update

```text
test_new_branch_without_update (test_adep.GateTests.test_new_branch_without_update)
新分支最后提交没有更新交接时拒绝，即使没有 upstream。 ... ok

----------------------------------------------------------------------
Ran 1 test in 49.288s

OK
```

### test_placeholder

```text
test_placeholder (test_adep.GateTests.test_placeholder)
模板占位符不能用于打快照。 ... ok

----------------------------------------------------------------------
Ran 1 test in 32.181s

OK
```

### test_pretool

```text
test_pretool (test_adep.GateTests.test_pretool)
检查独立 push、git.exe、复合命令、跳过 Hook 及普通 Bash。 ... ok

----------------------------------------------------------------------
Ran 1 test in 90.441s

OK
```

### test_repair_without_backup

```text
test_repair_without_backup (test_adep.GateTests.test_repair_without_backup)
旧版没有备份时，必须显式按交接重建，原件保留并标记阻塞。 ... ok

----------------------------------------------------------------------
Ran 1 test in 40.483s

OK
```

### test_session_and_compact

```text
test_session_and_compact (test_adep.GateTests.test_session_and_compact)
读取交接、手动压缩阻断和自动压缩保留恢复指令。 ... ok

----------------------------------------------------------------------
Ran 1 test in 46.857s

OK
```

### test_stale_after_commit

```text
test_stale_after_commit (test_adep.GateTests.test_stale_after_commit)
交接之后再提交代码，原生 Git 和 Claude 均拒绝。 ... ok

----------------------------------------------------------------------
Ran 1 test in 61.562s

OK
```

### test_state_cli_concurrent_updates

```text
test_state_cli_concurrent_updates (test_adep.GateTests.test_state_cli_concurrent_updates)
多个进程同时登记不同任务，不丢失更新或产生半截 JSON。 ... ok

----------------------------------------------------------------------
Ran 1 test in 64.335s

OK
```

### test_state_recovery

```text
test_state_recovery (test_adep.GateTests.test_state_recovery)
保留损坏原件，显式恢复有效备份并标记阻塞，不伪造完成。 ... ok

----------------------------------------------------------------------
Ran 1 test in 77.991s

OK
```

### test_stop_and_posttool

```text
test_stop_and_posttool (test_adep.GateTests.test_stop_and_posttool)
Leader 未完成阻断，等待确认放行，S9 验收后通过，修改后给出提示。 ... ok

----------------------------------------------------------------------
Ran 1 test in 66.126s

OK
```

### test_task_and_agents

```text
test_task_and_agents (test_adep.GateTests.test_task_and_agents)
登记任务无证据时阻断，有证据后通过；未登记调查 Agent 放行。 ... ok

----------------------------------------------------------------------
Ran 1 test in 74.878s

OK
```

### test_worktree_bootstrap

```text
test_worktree_bootstrap (test_adep.GateTests.test_worktree_bootstrap)
共享原生 Hook，工作树各自初始化独立状态。 ... ok

----------------------------------------------------------------------
Ran 1 test in 44.669s

OK
```

