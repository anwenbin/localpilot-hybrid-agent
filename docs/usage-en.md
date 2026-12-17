# LocalPilot AI developer preview
On Windows, install Python 3.14 and provide a local Ollama server at 127.0.0.1:11434. From the repository root, run scripts/setup.ps1, scripts/test.ps1, then scripts/start.ps1 in PowerShell. The gateway reports the actual port. Open /docs for the API schema. Use /v1 as the OpenAI-compatible base URL. The gateway does not download weights. Stop with scripts/stop.ps1.
 
Run scripts/package.ps1 to build data/localpilot.vsix. Use VS Code's Install from VSIX command in a trusted local workspace. The preview assumes port 18080. Connect the local .runtime.key via the sidebar for task management. The key is stored via SecretStorage. Selection edits require review and apply to a saved file as an unsaved editor change. Do not execute untrusted generated code. Task approval accepts a review, not shell access.
 
Keep the gateway private. See SECURITY.md for local storage and access assumptions. The default chat path never uses a paid provider. Model benchmarking is optional and runs only against existing local tags.
