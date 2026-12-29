# 首次发布到 GitHub（维护者指南）

本仓库已整理为公开测试版 v1.9.0-beta.4 源码。发布前确认 MIT 授权与版权归属；如果原始规则包含第三方材料，保留其要求的许可与署名。LICENSE 默认版权声明为 `2026 ADEP contributors`，可由实际权利人决定是否改成自己的 GitHub 用户名。ADEP 名称尚未完成商标或全面重名核查。

1. 在 GitHub 创建空的 `adep` 公共仓库，不勾选自动初始化 README、License 或 gitignore。
2. 解压发行包，进入包含 README.md、CLAUDE.md 和 `.github/` 的根目录。不要只上传 ZIP 文件；确认隐藏目录也纳入版本控制。
3. 在自己的终端执行以下命令（将 URL 替换为实际仓库地址）：

```bash
 git init -b main
 git add .
 git diff --cached --stat
 git commit -m "Initial public beta: ADEP v1.9.0-beta.4"
 git remote add origin https://github.com/YOUR_USERNAME/adep.git
 git push -u origin main
```

若该仓库已初始化 ADEP 门禁，必须先按完整协议更新、绑定并提交真实 TODO 和 HANDOFF，并通过门禁；不得为发布而绕过门禁。本源码包不包含伪造的交接文件，也不包含 `.git` 或用户的全局配置备份。

4. 查看 Actions 的六个矩阵任务并修复真实失败。建议在 GitHub 安全设置中启用私密漏洞报告。在 Release 页面发布 `v1.9.0-beta.4` 预发布版本；若已安装的原生门禁阻止标签推送，按项目权限及规范设计标签发布流程，不得直接跳过门禁。现有脚本默认不接受标签推送。
5. 在仓库 About 中设置描述：

   `A leader-driven, quality-gated development protocol for AI coding agents.`

   推荐 Topics：`claude-code`, `ai-agents`, `agentic-workflow`, `git-hooks`, `software-engineering`, `developer-tools`, `tdd`。

不要宣称 Windows、macOS 或真实 Claude Code 集成已经全面通过，直到实际获得验证证据。正式稳定版发布前建议补充端到端测试及卸载工具。
