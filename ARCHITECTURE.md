# Gateway 0.1
FastAPI + Pydantic 校验请求，HTTPX 异步转发到固定回环地址，禁用环境代理和跳转。Ollama 原生 tags/ps 用于发现与状态，兼容接口保留 SSE 和工具参数。只接受有本地摘要的模型，拒绝远程标记。工具仅传递，不执行。psutil 与按需 nvidia-smi 无后台轮询。暂不引入数据库。
依据 [Ollama](https://docs.ollama.com/api/openai-compatibility)、[Chat](https://platform.openai.com/docs/api-reference/chat/create)、[FastAPI](https://pypi.org/project/fastapi/)、[Python](https://www.python.org/downloads/)、[VS Code](https://code.visualstudio.com/api)。复用 3.14 和现有 Ollama，实际依赖见 requirements.lock。安装元数据中 FastAPI/Pydantic/pytest 为 MIT，HTTPX/Uvicorn/psutil 为 BSD-3-Clause。Dulwich 仅用于本地 Git 初始化（Apache-2.0 或 GPL-2.0+）。发布前复查传递依赖和模型许可，项目许可待用户决定。

## 0.2 设计更新
SQLite 存储状态事件、任务结果和微元账本，BEGIN IMMEDIATE 串行化并发预留。FTS5 在独立数据库按白名单索引。Agent 单并发，超时 150 秒，恢复时重新执行，避免并发加载大模型。顾问适配器禁用环境代理，按主机、单任务授权、敏感信息和预算检查；当前自动升级仅覆盖连续不完整的输出。MockTransport 隔离测试。工具层仅允许固定命令。VS Code 原生 JS 扩展无前端运行依赖，CSP nonce、textContent、SecretStorage 和原生 Diff，延后 Markdown。MIT 许可已由用户授权代选。
0.3 将独立 11439 与共享 11434 合并发现。顾问密钥按 HTTPS API 地址隔离，配置文件每次使用重新读取。Dify 使用原生 Ollama 插件以保留 SSRF 防护。
