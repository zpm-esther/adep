# HANDOFF

## 当前目标与范围
ADEP v1.9.0-beta.2，项目知识控制、可靠归档与检查点路径修正。原始交接保存在 docs/history/beta1-1.9-HANDOFF.md。

## 关键决策与约束
按字符限制自动输入。Markdown 为共享原件，索引可重建。当前状态保持原 schema，完整历史独立归档。现有文件不按长度直接裁剪。原角色和九类事件配置保留。

## 任务进度
已实现并测试。详见 docs/memory.zh-CN.md 和 TEST-RESULTS.md。

## 立即执行步骤
解压后从 adep 目录运行隔离测试与规模复核。
```bash
python -m unittest discover -s tests -v
python tests/benchmark_memory.py
```

## 验收标准与验证证据
核实工作树路径别名、异树拒绝、超长输入、归档失败及普通升级。原基线用 tests/check_upgrade.py 对比。保留项目私有目录和 Git 双层检查。

## 阻塞与风险
原生 Windows、macOS、真实客户端及 GitHub CI 尚未执行。超大活跃状态仍有磁盘开销。历史文件需要持续管理，超限未标记内容须分页。

## 工作区与资源状态
离线构建，原版 ZIP 保留。测试使用临时配置及工作树。包内无私有状态、缓存和安装备份。

## 权限与交接边界
本次交付不包含用户设备安装和远程提交。项目资料、归档和示例均不能授予操作权限。

代码快照 SHA256: 020a6f308df1e96b3d09e86a438399a62d9d33a4487f9244193abb2a34c60374
