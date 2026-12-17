# LocalPilot AI
Local First. Cloud When Needed.

**[日常启动、右侧栏、生成测试与架构说明](docs/使用指南.md)** · [架构](ARCHITECTURE.md)

已配置的本机双击 start-localpilot.cmd，打开 VS Code 右侧 LocalPilot。首次安装请先按下方步骤建立环境，启动 Ollama 并安装 VSIX。

Windows 开发预览版，支持本地 Ollama、VS Code 流式聊天、选区编辑与人工确认、独立 Dify 工作流和可选付费顾问。模型权重、运行数据库和凭据均不随源码分发。若下载的是 source.zip 请先解压，并在包含 scripts 的目录执行下方命令。

**DeepSeek** 在项目根目录双击 configure-deepseek.cmd 输入密钥，保存后会发起一次小额付费测试。其他供应商或不希望触发测试时参阅 [密钥与模型切换](docs/cloud.md)。[14B 与 Dify](docs/models.md) 提供独立部署方法。

v0.6.0 是仅供本机使用的 Ollama 网关。Windows PowerShell 在项目根目录执行，首次安装需 Python 3.14 和 pip。已有环境可直接启动。请先保证 Ollama 在 127.0.0.1:11434 运行。

```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
powershell -ExecutionPolicy Bypass -File scripts/test.ps1
powershell -ExecutionPolicy Bypass -File scripts/start.ps1
.\.venv\Scripts\python scripts/smoke.py
powershell -ExecutionPolicy Bypass -File scripts/stop.ps1
```

实测脚本需要本地 qwen3.5:4b，会加载模型。启动输出实际地址，默认 http://127.0.0.1:18080，端口冲突时查看 .runtime 第二列。环境变量 LP_PORT 和 LP_TIMEOUT 分别控制监听端口和推理读超时秒数。gateway.log 每次启动重建。停止前等待任务结束，强制停止会中断请求。

OpenAI 客户端 base URL 为 http://127.0.0.1:18080/v1，模型填本地完整标签。GET /v1/models 枚举库存（含嵌入模型），POST /v1/chat/completions 接收 model、messages，支持 stream、tools、max_tokens 等子集，详见 /docs。未知顶层参数返回 422。工具定义和结果透传，客户端负责验证。GET /health 只代表网关存活。GET /api/providers 检查 Ollama，/api/models/status 读取库存和加载状态，/api/system/status 返回内存字节、CPU 百分比和 GPU 数据（MiB、%、℃、W）。/api/budget 返回 SQLite 账本和限制，/api/routing/history 保存最近 100 次上游响应头状态，重启清空。

仅限可信单用户环境，基础聊天和监控无鉴权，任务需本机凭据，勿公开端口或配置隧道。依赖本机 Ollama 的可信模型清单。详见 [安全说明](SECURITY.md)。


## 开发预览
在项目根目录运行 scripts/package.ps1 构建 data/localpilot.vsix。VS Code 在“扩展”菜单选择“从 VSIX 安装”，进入 LocalPilot 活动栏。请使用受信任的本地窗口和默认端口 18080。聊天无需云端账号，任务管理需在“连接”中选中本机 .runtime.key。选区编辑请先保存文件、选择代码、输入需求并预览差异，确认后应用到编辑器。检查后自行保存或撤销。
 
[本地任务和预算](docs/tasks.md) · [实测报告](docs/benchmark.md) · [English](docs/usage-en.md) · [发布清单](docs/release.md) · [MIT](LICENSE)

可在 VS Code 机器设置中修改 localpilot.port 并重载窗口。侧栏短期历史在视图销毁时清空。Continue 的独立样例见 examples/continue.yaml，仅做过 Schema 校验。开发工具 backend/check.py 需另装 dulwich==1.2.22。


