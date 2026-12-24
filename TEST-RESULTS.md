# ADEP v1.9.0-beta.2 验证记录

2026-12-24，Linux，Python 3.12.16，Git 2.56.1。独立临时配置、模拟 Claude 事件、真实本地 Git 仓库。

- 基线 ADEP-v1.9.0-beta.1.zip，SHA256 为 1f9906d0e1710f9b3f7f5cfc8bbdf793cd6a395d877597fabf3f03ad9db09325。
- 默认环境和 GIT_CONFIG_COUNT=1、GIT_CONFIG_KEY_0=core.autocrlf、GIT_CONFIG_VALUE_0=true 两组，均为 145/145 通过，各按测试 ID 分为五个独立进程。原 125 个测试全部保留，新增 20 个。测试入口为 python -m unittest discover -s tests -v。
- test_report_saves_without_completing 显式传入 self.repo.resolve()。保存及读取入口也统一 resolve，保留 SHA256 与工作树校验。新增 .. 别名、真实目录符号链接、另一工作树复制检查点拒绝。原生 Windows 的 8.3 和 macOS /private 映射仍待 CI 复验。
- 以 beta.1 进行到 S6 的任务，经过中文及空格目录、Compact 升级、认领推进 S7、切换完整模式。核对原有主状态、检查点、交接、Git Hook、权限、用户模型、doctor 和零安装备份策略。
- 规模脚本 tests/benchmark_memory.py 在 500 模块、100 个历史分片共 10,000 任务及 100,000 条事件、两份各 1,000,000 字符的入口下测得，首次与建库后 SessionStart 均为 3,268 字符。本次样本分别用时 0.095 和 0.138 秒。重建 0.314 秒，末尾关键词检索 0.272 秒。单次观察不代表稳定性能保证。另有 10,000 个活动任务的分页测试。
- 兼容性脚本 tests/check_upgrade.py 可对照干净 beta.1 源码目录，检查路径、角色、测试名和全局规则顺序。原 111 条路径仍在，54 个角色及 settings.json 不变。早期 compare_release.py 保留作为历史比较工具。
- 相对旧版增加项目知识层、操作手册和回归脚本。自动归档复制原文，只有显式标记区及受管历史入口会被轮换，项目长期约束由 Leader 核实登记。字数上限针对特定输出，旧的完整导出不受限。未执行真实 Claude Code、GitHub Actions、原生 Windows/macOS 验收。
