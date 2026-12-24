# HANDOFF

## 当前目标与范围
将 GitHub zpm-esther/adep 的 beta.4 升级为 v1.9.0-beta.1 可安装 ZIP。旧任务归档见 docs/history/beta4-HANDOFF.md。

## 关键决策与约束
保留 FULL 默认规范和原有单轮模式。会话偏好仅对同一会话与工作树有效。Leader 显式认领并核对接管依据。旧任务重派后按 attempt 接收结果。直接覆盖安装只在本次写入期间保留回滚数据。

## 任务进度
已完成执行逻辑、安装器、文档和隔离回归用例。用户本机部署、CI 和远程发布均不在此次交付范围内。

## 立即执行步骤
在解压后的 adep 目录复核。若准备安装，先确认不再需要预览列表中的旧安装副本，并单独保留自定义规则。
```bash
python -m unittest discover -s tests -v
python install.py backups --preview
```

## 验收标准与验证证据
见 TEST-RESULTS.md 和 tests/test_reliability.py。用 tests/check_upgrade.py 对照原始 beta.4 目录。核心规范保留，版本标题和下一轮默认模式说明已更新。

## 阻塞与风险
Hook 依赖客户端事件及正确的标识。工作树认领仅约束受管状态写入，不能阻止外部进程直接写文件。用户若自定义过全局入口，应使用 --keep-claude 并合并规则。安装进程被强制终止时需重新安装并核查。

## 工作区与资源状态
基线 main cc304c2c96b58ca7b8de029f3199a1c96437ad53。包中不含测试仓库、用户密钥、全局配置副本、运行时状态或工作树私有文件。

## 权限与交接边界
仅本地交付。旧版记录中的安装及推送授权不适用于当前版本。任何后续提交和推送仍须遵守项目与用户授权。

代码快照 SHA256: 0ab77150db10d71bc99a525cad6d0a308fa9b5ecaf0b0b3c1c996cd76e6c12b5
