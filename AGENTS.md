# 开发约定
开始先读本文件、PROJECT_STATUS.md、HANDOFF.md、ROADMAP.md、CHANGELOG.md、ARCHITECTURE.md，再运行 git status（缺失时用 .\.venv\Scripts\dulwich status）。目录见 HANDOFF，命令见 README。保持 API、Provider、监控分离。每次更改运行离线测试，接口变动做本机联调，记录结果、限制和交接。不得覆盖用户变更、修改其他项目、提交凭据与权重、直接执行模型输出、擅自联网传送数据、下载大型模型、付费或发布。

测试须使用临时 SQLite，禁止接入生产凭证。开发环境额外安装 dulwich==1.2.22 用于 Git CLI 替代。backend/check.py 在受信任仓库内执行固定 Git 检查和 pytest。扩展独立测试见 scripts/editor-test.ps1。当前公开名称存在混淆风险。未经确认禁止发布、付费和大型下载。
公开源码包不包含私有交接记录，缺少 PROJECT_STATUS 和 HANDOFF 时从 ROADMAP 与 CHANGELOG 接续。
0.4.0 测试入口 scripts/verify-samples.ps1。仅运行已人工审查的生成目录。新工作区先阅读 docs/使用指南.md。
