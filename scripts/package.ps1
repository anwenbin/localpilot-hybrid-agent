$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\.."
$env:Path="$pwd\.venv\Scripts;$env:Path"
if (!(Test-Path .venv\Scripts\node.exe)) {
    .\.venv\Scripts\python -m pip install nodejs-wheel==24.19.0
}
if (!(Test-Path .venv/build/node_modules/@vscode/vsce/vsce)) {
    npm install --prefix .venv/build --ignore-scripts --no-audit --no-fund @vscode/vsce@4.1.1
}
New-Item data -ItemType Directory -Force | Out-Null
Set-Location vscode-extension
node --check extension.js
if ($LASTEXITCODE) {exit 1}
node ../.venv/build/node_modules/@vscode/vsce/vsce package --no-dependencies --allow-missing-repository --out ../data/localpilot.vsix
exit $LASTEXITCODE


