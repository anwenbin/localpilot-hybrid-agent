# Gateway 0.1
FastAPI + Pydantic 校验请求，HTTPX 异步转发到固定回环地址，禁用环境代理和跳转。Ollama 原生 tags/ps 用于发现与状态，兼容接口保留 SSE 和工具参数。只接受有本地摘要的模型，拒绝远程标记。工具仅传递，不执行。psutil 与按需 nvidia-smi 无后台轮询。暂不引入数据库。
依据 [Ollama](https://docs.ollama.com/api/openai-compatibility)、[Chat](https://platform.openai.com/docs/api-reference/chat/create)、[FastAPI](https://pypi.org/project/fastapi/)、[Python](https://www.python.org/downloads/)、[VS Code](https://code.visualstudio.com/api)。复用 3.14 和现有 Ollama，实际依赖见 requirements.lock。安装元数据中 FastAPI/Pydantic/pytest 为 MIT，HTTPX/Uvicorn/psutil 为 BSD-3-Clause。Dulwich 仅用于本地 Git 初始化（Apache-2.0 或 GPL-2.0+）。发布前复查传递依赖和模型许可，项目许可待用户决定。

## 0.2 设计更新
SQLite 存储状态事件、任务结果和微元账本，BEGIN IMMEDIATE 串行化并发预留。FTS5 在独立数据库按白名单索引。Agent 单并发，超时 150 秒，恢复时重新执行，避免并发加载大模型。顾问适配器禁用环境代理，按主机、单任务授权、敏感信息和预算检查；当前自动升级仅覆盖连续不完整的输出。MockTransport 隔离测试。工具层仅允许固定命令。VS Code 原生 JS 扩展无前端运行依赖，CSP nonce、textContent、SecretStorage 和原生 Diff，延后 Markdown。MIT 许可已由用户授权代选。
0.3 将独立 11439 与共享 11434 合并发现。顾问密钥按 HTTPS API 地址隔离，配置文件每次使用重新读取。Dify 使用原生 Ollama 插件以保留 SSRF 防护。

## 0.4.0 从输入到文件

```mermaid
flowchart TD
  View[VS Code 右侧 Webview] --> Ext[扩展宿主]
  Ext -->|本机 HTTP| API[FastAPI 18080]
  API -->|对话和编辑| Local[Ollama 11434]
  API -->|独立服务和内存检查| Large[Ollama 11439]
  API -->|新建文件| Validate[结构化生成与语法检查]
  Validate --> Local
  Validate -->|返回源码预览| Ext
  Ext -->|用户确认后排他写入| Files[工作区 tests 新目录]
  API -->|带本机令牌的审查| Tasks[任务状态机]
  Tasks --> Local
  Tasks -->|用户同意且本地重复失败| Gate[敏感检查与预算预留]
  Gate --> Cloud[DeepSeek 或兼容供应商]
  Cloud -->|建议返回本地复核| Tasks
  Tasks --> DB[(SQLite 任务与事件)]
  Gate --> DB
  Dify[独立 Dify 应用] --> Local
```

视图通过 package.json 的 secondarySidebar 注册，panel.html 使用 CSP 和文本节点展示模型回复。extension.js 处理 SSE、取消、内存历史、选区差异和审查状态。files.js 拒绝路径分隔符、设备名和重复名称，创建随机子目录，使用 wx 防止覆盖。后端 drafts.py 对已安装扩展的专用提示前缀启用按行 JSON Schema 生成。示例请求拆为两份，逐个验证并有限重试，Python 仅编译不执行。语法正确无法保证逻辑正确。模型从不直接控制文件系统。

启动经过 start-localpilot.cmd 和 scripts/daily.ps1。系统密钥与主机路径不随仓库分发。费用统计使用整数微元，SQLite 在事务内预留与结算，统计页拆分待结算预留和按已知用量计算的估算。

## 0.5.0 · 2026-12-17

扩展 workspace.js 在 VS Code 扩展宿主遍历本地工作区，按忽略规则过滤并从打开的文档或磁盘读取。面板只接收文本。普通本地聊天走 /v1/chat/completions。选择 API 后按次预览，使用网关认证调用 /api/cloud/chat。服务端核对配置、敏感内容和预算，再通过 OpenAI 兼容供应商结算。审查任务仍单独运行。

## 0.6.0

explore.js 复用当前工作区清单，运行有限次数的只读查询。审查任务接收当前 VS Code 工作区的证据快照，旧 API 的显式项目路径保留。changes.js 在 VS Code 宿主预检原文、路径和文件版本，使用 WorkspaceEdit 批量写入并撤销。project-tests.js 由用户选择 VS Code 任务或项目虚拟环境中的 pytest 文件。服务端负责 API 预检、预算和结算。
