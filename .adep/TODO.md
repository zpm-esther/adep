# TODO

详细交接：[HANDOFF.md](./HANDOFF.md)

## 当前目标
- 目标及范围：完整模式安装并提交推送 ADEP v1.9.0-beta.4 更新到 https://github.com/zpm-esther/adep.git（main），并发布 v1.9.0-beta.4 tag 与 GitHub Release。
- 任务级别：L2
- 当前阶段：S9

## 任务状态
- [x] 核对 v1.9.0-beta.4 更新文件（按需补读、短入口行定位、`.adep/docs/` 归集、adep_context/adep_search 模块与测试）
- [x] 完整模式执行 install.py global 并核对全局文件、54 角色与 doctor（证据：全部模块 diff 一致、agents --check 与 doctor OK）
- [x] 更新交接文档、绑定快照并提交推送（证据：见 HANDOFF.md 与实际远程核对）
- [ ] 创建 v1.9.0-beta.4 tag、Release 包与 Latest 标记

## 阻塞与验证结论
- 当前阻塞：无
- 验证摘要：本轮未重跑全量测试；全局安装、repo . --check、agents --check 与 doctor 检查通过。

## 工作区状态
- 分支与基线提交：main；上一提交 3f4154a（v1.9.0-beta.3），本次提交为 v1.9.0-beta.4 更新
- 本次改动及用户已有改动摘要：用户提供 beta.4 更新（CLAUDE.md、hooks/adep.py、hooks/adep_context.py、hooks/adep_search.py、`.adep/docs/`、文档与 tests 等）；本次仅执行完整模式全局安装、交接更新与提交推送，未修改用户更新内容。
