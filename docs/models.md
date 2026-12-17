# 独立模型服务和 Dify
先启动常用 Ollama（11434）。如需约 9 GB 的 qwen2.5-coder:14b，可用 scripts/large.ps1 -Pull，在项目 data/models 保存独立权重。重启电脑后仅运行 scripts/large.ps1 即可复用已下载文件。脚本可通过 -Ollama 指定可信 ollama.exe，默认使用正在运行的进程路径。之后启动网关。11439 仅监听回环地址，设置单模型和 2048 上下文。停止网关不会停止独立模型进程。

测试 14B 前先确认共享 Ollama 空闲。可用系统内存不足 5 GiB 时网关拒绝启动 14B。这个门槛不保证一定能运行。先尝试短请求再做负载测试。不要为测试关闭无关任务、改变系统分页或驱动设置。
 
Dify 1.21 的独立应用可在网关所在项目执行 python scripts/dify.py 生成 data/LocalPilot-native.yml，再从工作室导入。需配置 Ollama 插件和 qwen3.5:4b。该工作流直接走插件，不依赖网关、不调用云端。另有受限 POST /integrations/dify/review 用于允许本地 HTTP 的部署，需独立的 data/dify.key，不能用于调用任务。不要为此禁用 SSRF 防护。
