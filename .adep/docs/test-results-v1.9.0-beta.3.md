# ADEP v1.9.0-beta.3 验证记录

Linux 上按测试 ID 分 5 组运行 152 项，全部通过。基线 145 项原有测试保留，增加 7 项审查提示测试。可在解压目录运行 python -m unittest discover -s tests -v。

- 参考区间边界、长函数提示仍成功退出、短函数的人工风险、未知指标不推断、无效输入、批量读取、完整及 Compact 安装入口均有覆盖。
- 保留原 118 个文件路径、54 个角色及原有配置。检查方法为 python tests/check_upgrade.py 原版目录。原有回归覆盖归档、检查点路径、Git 推送与会话边界。
- 本次新增的命令不解析语言源码，未对真实项目工具的度量准确性或模型是否遵循建议做出保证。原生 Windows、macOS、真实客户端和远程 CI 待验证。上版报告见 docs/test-results-v1.9.0-beta.2.md。
