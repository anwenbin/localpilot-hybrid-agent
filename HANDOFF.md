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
