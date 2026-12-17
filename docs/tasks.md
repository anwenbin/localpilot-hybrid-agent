# 本机任务与权限
仅在本机可信账户运行。GET /health、/api/system/status、/api/models/status、/api/providers、/api/budget、/api/routing/history、/v1/models 和 POST /v1/chat/completions 沿用旧接口。任务路由必须附 Authorization Bearer，密钥由网关首次写入 .runtime.key。不要把密钥粘贴到聊天或命令历史。示例见 scripts/task_smoke.py。

POST /api/tasks 提交 goal、model，可选 path 为本项目相对源码路径。任务只读，输入上限 8000 字节，最多同时运行一个任务。GET /api/tasks/{id} 查看结果，追加 /events 查状态。POST 后缀 /pause、/resume、/cancel、/approve 分别暂停、从头重新执行、取消、人工验收。重启时未完成推理转为暂停。人工验收不会授权执行工具。数据库 data/tasks.sqlite 含明文目标和结果。data/index.sqlite 仅索引 backend/project.py 列出的项目文件。
 
默认 Economy，allow_advisor 默认为 false。侧栏默认 Local Only，可为审查任务选择其他模式。顾问只在本地连续不完整时尝试，可按 docs/cloud.md 配置加密凭据，或在服务进程中显式配置 LP_PAID_HOST、LP_CLOUD_BASE（含 /v1 的 HTTPS 地址）、LP_API_KEY、LP_CLOUD_MODEL、LP_PRICE_INPUT、LP_PRICE_OUTPUT、LP_PRICE_CACHED（每百万 token 人民币单价），并在任务中单独允许。仅目标文本会提供给顾问，禁止在目标内放敏感信息。正则检查不能保证识别全部敏感信息。未做真实收费测试，不建议启用。任务状态事件不记录密钥。预算以 LP_LIMITS JSON 设置，字段见 backend/localpilot/policy.py，未知价格拒绝，实际用量缺失保留预留。超限请求当前拒绝，尚无人工增额通道。预算仅覆盖本进程管理的请求。
 
脚本 backend/check.py 由开发者显式启动，运行固定 Git 状态、差异和测试命令。项目测试代码可执行，只在可信工作区运行。模型没有命令执行权限。

GET /api/tasks 返回最近 100 条任务编号和状态。可分别读取详情和事件导出为 JSON。清除单个已结束任务需 DELETE /api/tasks/{id} 且 Confirm 请求头等于完整编号。只删除任务和状态事件，费用账本保留。操作不可恢复。

可选 checks 最多四个不同的只读动作，支持 get_system_status、get_gpu_status、list_directory、search_text。搜索词用 search 指定。文件列表和搜索仅覆盖 backend/localpilot 的 Python 模块。tools_only=true 时直接返回观察结果，不加载模型，详见 scripts/l0_smoke.py。未指定时把检查结果作为不可信上下文提供给本地审查。

