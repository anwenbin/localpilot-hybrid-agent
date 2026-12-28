# LocalPilot AI

**Local First. Cloud When Needed.**

LocalPilot 是一个面向 Windows 的本地优先 AI 编程助手开发预览版：通过本机 Ollama 提供兼容 OpenAI 子集的网关，在 VS Code 右侧栏中进行流式聊天、选区编辑与工作区任务；也可以在明确配置后接入自定义或独立部署的大模型服务。

> **当前版本：v0.6.0 · Windows 开发预览。** 本仓库只包含源码、配置模板、文档和测试，不包含运行时密钥、模型权重或数据库。首次安装和使用步骤以下文及链接的开发指南为准。

## 能做什么

- **本地模型网关**：Python 服务默认监听回环地址，提供流式聊天、工具定义透传和模型状态查询，供 VS Code 扩展或兼容客户端使用。
- **VS Code 侧边栏**：右侧 LocalPilot 面板提供流式聊天、工作区上下文与任务操作；工作区探索、多轮任务和修改审阅可通过连接本机网关使用。
- **选区编辑，人工确认**：选中代码后输入修改需求，先预览差异，确认后应用到编辑器，再由你检查、保存或撤销。
- **预算与本机路由信息**：SQLite 账本与限额、供应商健康状态、模型库存及最近路由状态在本机提供，帮助开发和排查调用；这些信息不等于精确计费系统。
- **可选的云端与独立部署**：本地 Ollama 是基础路线；自定义付费供应商、独立大模型运行和工作流选项参阅[密钥与模型切换](docs/cloud.md)、[模型与 Dify 部署说明](docs/models.md)。不配置云端也可以使用本地模型的基础对话。

适合想在自己的 Windows 电脑上了解、使用或二次开发本地 AI 编程助手的开发者。它不是面向不可信多租户的公网服务。

## 环境要求

- Windows；首次安装需要 Python 3.14 和 pip（见 [`pyproject.toml`](pyproject.toml)）。
- 本机安装并启动 [Ollama](https://ollama.com/)，保持 `127.0.0.1:11434` 可访问。
- 本地示例默认使用 `qwen3.5:4b`。模型权重需自行准备，不随源码分发；推理所需的内存/显存取决于模型与运行硬件。
- 安装依赖、构建扩展或选择云端时会使用网络；是否产生费用取决于所选供应商，见下文。

## 快速开始（Windows PowerShell）

以下为**基于项目运行脚本的使用说明，并非本次 GitHub 发布前重新验收的测试结果**。命令在仓库根目录执行；若下载的是源码压缩包，请先解压并进入包含 `scripts/` 的目录。

```powershell
# 1. 创建虚拟环境并安装 Python 依赖
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1

# 2. 运行项目自带检查（需要本地模型并可能加载模型）
powershell -ExecutionPolicy Bypass -File scripts/test.ps1

# 3. 启动本机网关，输出实际监听地址
powershell -ExecutionPolicy Bypass -File scripts/start.ps1

# 4. 安装扩展后，可在另一 PowerShell 中使用下方命令冒烟
..venvScriptspython scripts/smoke.py

# 5. 停止网关；请等待当前任务结束
powershell -ExecutionPolicy Bypass -File scripts/stop.ps1
```

完成环境安装后，也可运行 [`start-localpilot.cmd`](start-localpilot.cmd)。默认地址为 `http://127.0.0.1:18080`，端口冲突时以启动输出和 `.runtime` 第二列为准。`LP_PORT` 和 `LP_TIMEOUT` 分别控制监听端口和推理读超时秒数。`gateway.log` 每次启动重建；强制停止会中断请求。

### 安装 VS Code 扩展

```powershell
powershell -ExecutionPolicy Bypass -File scripts/package.ps1
```

该脚本构建 `data/localpilot.vsix`，产物不随仓库提交。在 VS Code 的“扩展”菜单中选择“从 VSIX 安装”，打开右侧 LocalPilot。使用受信任的本地窗口和默认端口 `18080`；任务管理需要在“连接”中选择本机 `.runtime.key`。若在机器设置中修改 `localpilot.port`，修改后重载窗口。侧栏短期历史随视图销毁而清空。首次运行、扩展打包和本地模型生成的详细行为以[使用指南](docs/使用指南.md)和项目脚本为准。

### 可选：使用付费供应商

本地 Ollama 不需要付费 API。DeepSeek 是可选的云端配置：[`configure-deepseek.cmd`](configure-deepseek.cmd) 保存密钥后会发起一次**小额付费测试**，不要在仅试用本地模型时运行，也不要在聊天、截图或提交记录中暴露真实密钥。其他供应商或不希望触发付费测试时，请按[密钥与模型切换](docs/cloud.md)手动设置。云端密钥、模型权重和运行数据库均不入库。

## 接口速览

OpenAI 兼容客户端的 base URL 为 `http://127.0.0.1:18080/v1`（以启动输出为准），模型填写本地完整标签。

| 入口 | 用途 |
| --- | --- |
| `GET /v1/models` | 查询模型库存，含嵌入模型 |
| `POST /v1/chat/completions` | 接收 `model`、`messages`，支持 `stream`、`tools`、`max_tokens` 等子集；未知顶层参数返回 `422`，详见 `/docs` |
| `GET /health` | 仅表示网关存活，不代表模型已就绪 |
| `GET /api/providers` | 检查 Ollama 与供应商配置 |
| `GET /api/models/status` | 模型库存与加载状态 |
| `GET /api/system/status` | 内存字节、CPU 百分比，以及可用时的 GPU 数据 |
| `GET /api/budget` | SQLite 账本和限制 |
| `GET /api/routing/history` | 最近 100 次上游响应头状态，重启清空 |

工具定义与结果透传，由客户端验证。基础聊天和监控无鉴权；任务管理需要本机凭据。只应在可信单用户机器上使用受信任的模型和工作区。

## 仓库导航

| 路径 | 内容 |
| --- | --- |
| [`backend/localpilot/`](backend/localpilot/) | 网关、路由、预算与运行后端 |
| [`vscode-extension/`](vscode-extension/) | 扩展入口、侧栏与编辑/工作区交互 |
| [`scripts/`](scripts/) | 安装、启动、停止、打包、冒烟与专项验证脚本 |
| [`backend/tests/`](backend/tests/) | Python 测试；另有若干 Node 脚本和扩展测试，说明见[使用指南](docs/使用指南.md) |
| [`docs/使用指南.md`](docs/使用指南.md) | 日常启动、右侧栏、工作区任务、编辑确认与架构说明 |
| [`ARCHITECTURE.md`](ARCHITECTURE.md)、[`SECURITY.md`](SECURITY.md) | 架构设计与安全边界 |
| [`docs/cloud.md`](docs/cloud.md)、[`docs/models.md`](docs/models.md)、[`docs/tasks.md`](docs/tasks.md) | 密钥与切换、模型部署、任务与预算 |
| [`PROJECT_STATUS.md`](PROJECT_STATUS.md)、[`CHANGELOG.md`](CHANGELOG.md)、[`ROADMAP.md`](ROADMAP.md) | 作者留下的阶段记录、变更和计划 |
| [`.github/workflows/check.yml`](.github/workflows/check.yml) | Windows CI 定义：安装锁定依赖、Python 测试与扩展语法检查 |

[English notes](docs/usage-en.md) · [扩展说明](vscode-extension/README.md) · [贡献指南](CONTRIBUTING.md) · [发布清单](docs/release.md) · [第三方说明](THIRD_PARTY.md) · [MIT 许可证](LICENSE)

## 验证与已知边界

- 仓库保留 Python/Node 测试、脚本和 CI 配置；[`PROJECT_STATUS.md`](PROJECT_STATUS.md) 与 [`docs/benchmark.md`](docs/benchmark.md) 中的通过数量、耗时或硬件结果是**各版本开发时的记录**，不是本次发布前重新测试的结果，也不能保证在其他机器复现。
- 本次 GitHub 发布做了发布态检查与有限的离线校验，不代表重新运行了整套模型、扩展 UI 或付费供应商验收。换机部署时请按脚本输出逐步确认环境与依赖。
- 这是开发预览。AI 输出可能出错，工具调用结果应由客户端或用户验证；接受编辑前应先检查预览差异，并自行保存或撤销。
- 源码和历史记录中的模型名、端口、测试数量是项目开发时的配置或记录，不应视为对任意硬件、模型标签或供应商都能直接工作。Continue 独立样例仅做过 Schema 校验。

## 安全与隐私

1. **仅限可信的本机单用户使用。** 不要将无鉴权网关直接暴露到公网、局域网或通过隧道转发。
2. API 密钥、`.runtime`、`.runtime.key`、日志、数据库、模型和构建产物不应提交；即使只是本地调试，也不要强制 `git add` 它们。
3. 编辑确认是重要边界：先在预览中审查文件差异，应用后检查、自行保存或撤销。发送给模型的内容可能进入日志、历史或下游供应商，请先阅读[安全说明](SECURITY.md)及相应配置文档。
4. 建议只在受信任的代码库、提示词和单用户配置下授权工作区任务，不要用真实生产密钥、未脱敏的私人代码或他人数据试验云端配置。

## 许可证

项目以 [MIT License](LICENSE) 发布。第三方组件、模型与可选服务的许可、费用和条款由各自提供方决定，详见[第三方说明](THIRD_PARTY.md)及相关文档。
