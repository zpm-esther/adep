# HANDOFF

## 当前目标与范围
完整模式安装并发布 ADEP v1.8.0-beta.4 更新到 GitHub 仓库 zpm-esther/adep（main）。非目标：不创建标签、Release 或开启远程分支保护。

## 关键决策与约束
- 按用户要求执行完整模式安装（`python install.py global`，未使用 `--compact`），全局规则、Hooks、安装器与 54 个角色已更新；`settings.json` 新增 `UserPromptSubmit`（含原 8 个共 9 个 Hook 事件），插件配置保留。
- 备份轮换策略已随 beta.4 生效：本次安装后 `~/.claude` 下按文件最多保留最近两份备份（当前 7 个 `.adep-backup-*`）。
- 改动范围：用户提供的 beta.4 更新（FULL/LITE/OFF 模式切换、跨平台交付规范、备份轮换与清理、tests/test_modes.py 13 项、tests/test_backups.py 4 项等），本次未修改其代码与文档内容。

## 任务进度
- [x] 核对 beta.4 变更并运行 Windows（Python 3.13.4）全量回归：101 项中 97 通过、4 skipped，156.613s，退出码 0。
- [x] 完整模式全局安装与验证通过：`agents --check`、`repo . --check` 通过，全局 `CLAUDE.md`/`hooks/adep.py`/`install.py` 与仓库一致。
- [x] 更新交接文档、绑定快照并提交推送（以推送后实际远程状态为准）。

## 立即执行步骤
在干净克隆中复验：

```bash
git clone https://github.com/zpm-esther/adep.git
cd adep
PYTHONUTF8=1 python -m unittest discover -s tests -v
python "$HOME/.claude/hooks/adep/adep.py" state show
```

## 验收标准与验证证据
- 验收标准：远程 main 包含 ADEP v1.8.0-beta.4 更新且 HEAD 与本地一致；全局安装为 beta.4 完整模式（9 个 Hook 事件）；测试通过。
- 验证证据：Windows / Python 3.13.4 下 `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v`，101 项中 97 通过、4 skipped（156.613s，退出码 0）；全局安装文件 diff 一致；推送后以 ls-remote 核对远程 main 与本地 HEAD。
- 未验证事项：真实 Claude Code 客户端重启后 UserPromptSubmit 模式切换与 LITE/OFF 行为的实际加载；Linux/macOS CI 由 GitHub Actions 另行验证。

## 阻塞与风险
无未决阻塞。风险与限制：本地 Hooks 非不可绕过安全边界；模式切换效果依赖真实客户端重启后验证。

## 工作区与资源状态
- 本地仓库 C:/mypro/JavaProject/adep，分支 main，origin 指向 https://github.com/zpm-esther/adep.git；上一提交 c3e92d7。
- 全局配置位于 ~/.claude 与 ~/.claude/hooks/adep、~/.claude/agents；`.adep/state.json`、`.adep/runtime/`、`.adep/tmp/`、`.idea/` 与 `__pycache__/` 均被忽略；无后台进程或临时服务运行。

## 权限与交接边界
用户已明确授权执行完整模式安装并推送本次更新。本次未执行强制推送、标签、分支删除或镜像推送操作。

代码快照 SHA256: 4cd5616ac14d2b1940f076e3df4b3a59d68588cc99887d31d873c196f3ade3c1
