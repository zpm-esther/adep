# ADEP v1.8.0-beta.4 验证记录

本地环境为 Linux x86_64、Python 3.12.16、Git 2.56.1。完整回归 101 项，原有 84 项全部保留，新模式测试 13 项、备份测试 4 项。开启 `core.autocrlf=true` 后完整套件 101 项均通过。

| 复核内容 | 检查结果 |
| --- | --- |
| 原版保留 | beta.3 的 99 个文件路径保留，原 CLAUDE.md 每行按序保留。54 个角色文件逐字节一致，原有 8 个事件配置按 JSON 结构逐项比对相同 |
| 工作流 | FULL 默认执行，LITE 差异提醒，OFF 本次跳过开发流程。显式续办、普通请求切回、Stop 后释放、压缩、会话重启、跨工作树隔离、异常标记和无会话标识均有回归 |
| 安全边界 | 临时模式不初始化新项目、不修改旧任务。带未提交交接的推送在三个模式下均被预检和本地裸仓库实际推送测试阻止 |
| 升级 | 由原 beta.3 安装并构造 L3/S6 工作，升级后核对主状态、项目文件、角色、原生门禁和自定义设置。模拟压缩及恢复，完成验收并实际推送到临时裸仓库，远端对象 ID 与本地 HEAD 一致。完整及短入口可切换 |
| 备份 | 多轮改动后每个路径保留两份，历史备份按文件名排序。验证预览只读、跳过无关文件和无效日期、隔离配置目录、安装失败不清理 |
| Windows 专项 | 保留 CRLF、LF、BOM、重复写入和 Git 换行转换测试。将短入口路径预期值改为与安装器一致的 resolve 结果。测试仍校验实际完整路径 |
| 测试工具 | 原 test_upgrade.py 仅修正上述路径断言并补充说明。compare_release.py 仍接受指定的 beta.1 原始 ZIP，检查原 Hook 内容相同并校验新增事件 |

## 本地复核

在解压后的 adep 目录运行以下命令。

```bash
python -m compileall -q install.py hooks tests
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p test_modes.py -v
```

Git 测试均使用隔离的临时目录。Claude Code 事件使用模拟载荷和实际脚本验证。没有在用户电脑安装、部署或发布，没有运行真实 Claude Code、Windows 8.3 路径环境、macOS 或本版 GitHub Actions。未证实模型在所有对话中均按规则执行。

[模式与用法](docs/modes.zh-CN.md) · [beta.3 原报告](docs/test-results-v1.8.0-beta.3.md)
