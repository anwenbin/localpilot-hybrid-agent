# 本机密钥与供应商配置

1. 在 Windows 用户账户下运行 scripts/setup.ps1。首次配置请先检查 configs/providers.json 的 base 是你信任的 HTTPS 地址。不要从不可信工作区运行配置工具。
2. 双击项目根目录的 configure-deepseek.cmd。在 API Key (hidden) 提示后输入 DeepSeek API Key 并回车，输入不会回显。使用 Windows DPAPI 存放在 data/cloud。随后脚本向所选 Flash 模型发送一次付费连通测试，只包含固定测试文字。只想配置而不测试时用下方 set 命令。
3. 在 VS Code 侧栏点刷新资源。普通聊天和选区编辑只走本地。只读审查选择 Economy 后，仅在你同意本次求助且本机连续输出不完整时允许顾问查看本次任务目标。明确不要在任务里粘贴密钥或敏感代码。模型切换不授予工具权限。Balanced 和 Performance 的复杂度差异尚未全面接入任务调度。
4. PowerShell 在项目根目录运行以下命令。list 仅显示配置状态。use 复用同一个 API 地址下已加密的凭据。off 停用配置文件选择，若另行设置了 LP_API_KEY 等兼容环境变量也需移除它们。
 
```powershell
.\.venv\Scripts\python backend/cloud.py list
.\.venv\Scripts\python backend/cloud.py set flash
.\.venv\Scripts\python backend/cloud.py use pro
.\.venv\Scripts\python backend/cloud.py test
.\.venv\Scripts\python backend/cloud.py off
```

要扩展供应商，将 configs/providers.json 复制到 data/cloud/providers.json，在 profiles 增加自定义名称。每个配置支持 base、model、input、output、cached 和可选 fx，单价为每百万 token，fx 表示每一计价货币单位可换算的人民币金额。base 为接口前缀（可带 /v1），自动追加 /chat/completions。使用 set 加新名称录入该地址专用的 Key。更换地址不会沿用原凭据。不要将 Key 写入 JSON。只支持 OpenAI Chat Completions 兼容格式。
 
DeepSeek 默认取 2026-12-17 [官方页面](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/) 所示高峰价，账本为保守估算，实际以供应商账单为准。额度预留超限或价格未知会拒绝请求。启动时可通过 LP_LIMITS 设置预算。DPAPI 仅保护静态存储，无法防止同账户恶意程序读取。
