# 本轮交接 · 0.2.0
先读 AGENTS、状态、架构、路线、变更，再检查 Git 和 /health。已在原工作区实现 backend/benchmark.py、localpilot 下 advisor、policy、tasks、tools、workspace 及测试、VS Code 扩展、CI、安装说明和 MIT。Node.js 24.19.0 通过项目 venv 的 nodejs-wheel 提供，vsce 4.1.1 位于 .venv/build。
 
已运行 python backend/benchmark.py、backend/project.py status、backend/check.py、scripts/smoke.py、tool_smoke.py、task_smoke.py、scripts/package.ps1、editor-test.ps1 及隔离 code --install-extension。所有 Python 命令使用 .venv。真实报告在 data/benchmark，VSIX 在 data/localpilot.vsix。测试数据已与真实任务库隔离。没有请求付费、下载权重、修改 Dify 或发布。
 
下一轮先处理选区差异回归、代理路由与预算审批缺口，核对现有扩展接入，详见 ROADMAP。14B 尚未测试，模型下载需单独批准。本地目录下的 .runtime.key 和 data 不可提交。
 ## 历史 0.1
本轮用 python -m venv .venv、pip install、dulwich init 创建环境和仓库。新增 pyproject.toml、requirements.lock、.gitignore、根目录 Markdown、backend/serve.py、backend/localpilot/{api,provider,system}.py、backend/tests/test_gateway.py 以及 scripts 下 setup/start/stop/test 和 smoke.py。执行 README 中启动、测试、停止和重启流程，另运行 python -m pip check。结果见 PROJECT_STATUS.md。停止校验已处理 Windows 命令行尾部空格。
 
下次先看 /health 和 /api/models/status，不要重复启动。验收后先补流取消和工具实测，再做可重复评分集。共享 Ollama，不停止或改配。


## 补充验证
首个检查点 736fc56。之后新增端口竞争和只读多工具任务测试，18 项通过。scripts/l0_smoke.py 用不存在的模型完成列表、搜索、GPU 三步。scripts/cancel_smoke.py 验证断开 SSE 后仍能推理。scripts/continue_check.py 采用已有 Anaconda 的 PyYAML、jsonschema 验证 examples/continue.yaml，未修改 Continue 用户配置。扩展重打包并隔离安装，宿主测试真实文档编辑、过期保护与撤销均通过。网关已重启。
本机 data/models 为独立模型。先运行 scripts/large.ps1，再启动网关。Dify 新应用 446c91f6-cc2f-49d5-8fbe-e1fb6aa94454 使用 qwen3.5:4b，已发布。首次 HTTP 草稿被内网拦截，data/LocalPilot.yml 含本机令牌禁止上传。当前脚本生成无令牌原生工作流。

0.3.0 本地提交 1b42cc4。公开仓库使用单独清理过的快照，勿推送含本地路径的历史。GitHub 连接器写入被 403 拒绝，网页成功上传根文件和 71 文件 ZIP，展开源码目录未完成。密钥填写入口 configure-deepseek.cmd，未配置时不得声称真实付费测试通过。下轮检查 /api/budget 和可用内存再执行实测。

## 0.4.0
先读 docs/使用指南.md。真实侧栏已完成生成与确认写入；tests/localpilot-1f96ed8c 是完整未手改样例。scripts/verify-samples.ps1 显式选取审查过的目录。测试后运行 daily.ps1 验证可启动已停止的 Gateway。本机 data/runtime.json 复用先前确认的 Ollama 路径。不要重新输入 Key 或无故计费。后续优先将兼容提示前缀迁移到独立文件协议，补充用户审批的安全测试执行和多项目隔离。

## 0.5.0 · 2026-12-17

侧栏入口见 docs/使用指南.md。安装 VSIX 后旧窗口需重新加载。编辑器测试在独立配置中打开当前项目，向测试面板发送 /read 并验证渲染、编辑和撤销。

## 0.6.0

重新打包后使用 scripts/verify-samples.ps1、scripts/editor-test.ps1 以及 scripts/explore-smoke.js。默认 VS Code 旧窗口须重新加载。
