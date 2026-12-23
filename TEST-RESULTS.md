# ADEP v1.9.0-beta.1 验证记录

2026-12-23 在 Linux、Python 3.12.16、Git 2.56.1 上使用独立临时配置、工作树和本地裸远程仓库。没有读写生产项目或用户的 Claude Code 配置。

## 可复验结果

| 项目 | 结果 |
| --- | --- |
| 默认配置 | 125 个独立测试，按用例分为 5 组运行，全部通过 |
| Git core.autocrlf=true | 124 个回归测试通过，追加文件变目录测试单独通过 |
| 上版对照 | 源码按原仓库 HANDOFF 中的 Git 树摘要复核。105 个基线路径仍在，54 个角色和 settings.json 内容相同。全局协议原有行中只改版本标题与默认模式说明，增加执行补充 |
| 测试变更 | 延续 101 项，新增 24 项。更新安装备份预期、已结项快照测试数据与只读咨询的 Stop 预期。保留 Windows resolve 路径断言、换行、BOM、交接冲突及真实本地推送测试 |
| 在途任务 | 旧版初始化含中文和空格的目录并进入 L1/S6。升级到 Compact 后对比交接、主状态、检查点、原生 Hook 的字节，保留用户模型和权限。新版认领推进到 S7，切回完整模式并执行 doctor |
| 安装失败 | 预检失败时保留历史备份。注入写入异常后恢复原文件并撤销新增文件。该机制只对可捕获的失败有效 |

## 在解压目录复验

```bash
python -m compileall -q install.py hooks tests
python -m unittest discover -s tests -v
python tests/check_upgrade.py /path/to/clean-beta4
```

最后一条使用干净的 beta.4 源码目录，比较路径、角色、事件配置、测试方法及协议顺序。tests/compare_release.py 是早期 beta.1 原始 ZIP 的严格比较工具，包含旧测试字节不变等历史假设，本次不以其作为验收标准。

## 未覆盖的环境

原生 Windows、macOS、真实 Claude Code、插件注入的额外 Hook 以及远程 GitHub Actions 尚未验证。使用客户端时需在 /hooks 核实重复命令来源。识别普通问答采用有限的前缀规则，歧义请求宜明确使用 [ADEP:ASK] 或 [ADEP:REPORT]。验收摘要只核查文件版本，无法证明测试结论真实，Leader 仍须核实证据。
