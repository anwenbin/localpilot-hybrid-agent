# Security
仅在可信本机单用户使用。默认聊天和监控接口无鉴权，禁止公开、端口转发及从不可信应用调用。任务接口需要 .runtime.key 的 Bearer 令牌。密钥、SQLite 内容及索引以明文保存在本机，依赖操作系统账户隔离。停止网关后可在本地备份并移走密钥，再启动重建并重新连接插件。不要提交运行目录。当前工具仅支持受限文本读取与差异预览，避免并发修改路径。模型回复不应视为经过验证的命令。
 
Report vulnerabilities privately to the maintainer before disclosure. Do not include live secrets or private project files. A public reporting channel has not been configured.
