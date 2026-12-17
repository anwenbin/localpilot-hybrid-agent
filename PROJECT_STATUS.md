# 当前版本 0.2.0 开发预览 · 2026-12-17
网关已重启，http://127.0.0.1:18080 在线。18 项 pytest 通过，Starlette TestClient 有弃用警告。真实 qwen3.5:4b 已验证普通、流式、工具参数、只读审查和暂停恢复取消。GET /api/tasks 重启读回 4 条记录。模拟顾问已验证本地失败、费用结算和本地复核，未发起任何付费请求。两组原生推理共 40 题，详见 docs/benchmark.md。
 
VS Code 1.151.0 的独立配置安装 VSIX 成功，扩展开发宿主已激活并聚焦视图。扩展宿主测试已完成真实编辑、过期保护、撤销，未覆盖 Webview 点击全链路。Windows 端口冲突、SSE 断流后再次推理、无模型 L0 三步检查实测通过。Continue 2.0.0 仅验证配置 Schema。没有向默认配置安装。MIT 源码许可。已知同类名称冲突。未达到 1.0 发布条件，剩余事项见 ROADMAP.md。
## 历史 v0.1.0 开发报告 · 2026-12-17
阶段验收就绪。实际空工作区 E:\测试\LocalPilot AI，建议目录不存在。Windows 11 家庭版，PowerShell 5.1.26100.9818，Anaconda Python 3.14.6 独立 venv，VS Code 1.151.0，Docker CLI 29.10.1，docker-desktop WSL2 运行中。PATH 未找到 Git、Node、py、ollama，使用 Dulwich 1.2.22 建立本地仓库。未配置远程。
 
7945HX 16 核 32 线程，15.19 GiB RAM，采样可用约 2 GiB。RTX 4060 Laptop 驱动 621.01，显存空闲 7947/8188 MiB，采样 55.57 ℃。C/D/E 盘空闲约 41.8/226.98/705.2 GiB。
 
复用 E:\测试\Local_Ai\bin 下 Ollama 0.40.22，邻近 models 有 blobs 和 manifests（未核实进程环境覆盖）。API 发现 qwen3:8b 和 qwen3.5:4b 均 Q4_K_M，bge-m3:latest 为 F16 嵌入模型。无下载或 Dify 配置变更。FastAPI 0.168.1、HTTPX 0.29.0、Pydantic 2.14.4、Uvicorn 0.58.0、psutil 7.2.2、pytest 9.2.0。PyPI 和 VS Code stable 接口版本与安装一致。Python 和 Ollama 最新稳定版本未独立确认，未安装 OpenAI SDK。
 
已启动 http://127.0.0.1:18080 。7 项 pytest 通过（GPU 缺失单测、6 项 Mock 集成用例），Starlette TestClient 提示未来迁移 httpx2。pip check 通过。七个 GET 端点均成功，未知模型 404。首次输出上限 80 时推理截断，改为 reasoning_effort=none、上限 256 后 qwen3.5:4b 回答 17+25 为 42，输入 24 输出 3 tokens，SSE 收到 DONE。停止后连接失败符合预期，重启复测成功。
 
限制包括无本地鉴权、未验证真实工具调用及流中断恢复、未验证端口冲突分支和编辑器接入。工具和消息内部字段由上游处理。内存紧张，不建议并行加载。无云端、持久化或实际预算扣减。等待阶段验收。


0.3.0 网关在 18080 运行。21 测试通过。14B Q4_K_M 8988124298 字节已校验，可用内存不足，未加载。独立 Dify 已发布并返回 42。真实 Key 尚未配置。

## 0.3.0 发布核验
GitHub https://github.com/anwenbin/localpilot-hybrid-agent 根目录和完整源码 ZIP 已公开，网页上传展开目录中断。源码包 71 文件，SHA-256 1ecd8227ad6dda5125b632d3852fc5d759f5f4042deef922533d9471445f8c6c，公网回读一致，解压后使用已有 venv 验证 21 项通过。VSIX 已在独立编辑器目录安装验证。常用 VS Code 未改动。DeepSeek 未配置，预算使用 0。Dify 直接使用 Ollama，关闭思考输出后测试 11+31 返回 42。14B 下载和摘要校验成功，未测试推理。

## 0.4.0 当前本机
默认 VS Code 已安装 localpilot-local.localpilot-ai@0.4.0，真实右侧栏选择 qwen3.5:4b 写入两批测试。第一批多余引号已修复，第二批四项无需修改。后端 23、生成用例 6、扩展文件安全 3 均通过。真实 DeepSeek Flash 测试返回输入 26、输出 1，单次估算 0.000060 元。另有历史预留 0.004646 元待核对。可用 RAM 波动低于 1 GiB，暂不加载 14B。线上 0.3.0 ZIP 与本地 0.4.0 分开。

## 0.5.0 · 2026-12-17

当前侧栏和网关使用 0.5.0。运行 scripts/verify-samples.ps1 与 scripts/editor-test.ps1。真实 4B 模型按指定路径读取断言返回 L1 和 L5，API 对话使用模拟供应商验证。

验证通过 30 项 Python 测试和 5 项 Node 测试，独立 VS Code 面板显示 5 个选项，工作区列出 92 个文件。默认用户已安装 0.5.0。

## 0.6.0

0.6.0 本机功能见使用指南。API 使用模拟供应商复测，网关升级到 0.6.0。

31 项 Python 测试和 6 项 Node 测试通过。真实 4B 模型两轮正确定位月度封顶公式。独立 VS Code 实测右侧栏模型列表和本机来源、多文件应用和撤销，以及通过任务运行 pytest（退出码 0）。默认 VS Code 已安装 0.6.0。
