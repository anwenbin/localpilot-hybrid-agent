param([string]$Ollama = $env:LP_OLLAMA_EXE,[switch]$Pull)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\.."
$env:OLLAMA_HOST='127.0.0.1:11439'
$env:OLLAMA_MODELS="$pwd\data\models"
$env:OLLAMA_NO_CLOUD='1'
$env:OLLAMA_MAX_LOADED_MODELS='1'
$env:OLLAMA_NUM_PARALLEL='1'
$env:OLLAMA_CONTEXT_LENGTH='2048'
$env:OLLAMA_KEEP_ALIVE='0'
if (!$Ollama) { $Ollama=(Get-Process ollama -ErrorAction SilentlyContinue | Select-Object -First 1).Path }
if (!$Ollama) { $Ollama=(Get-Command ollama.exe).Source }
if (!(Test-Path $Ollama)) { throw 'Set LP_OLLAMA_EXE to ollama.exe path' }
New-Item data -ItemType Directory -Force|Out-Null
$listener=Get-NetTCPConnection -LocalPort 11439 -State Listen -ErrorAction SilentlyContinue
if ($listener) {
    if (!(Test-Path data/ollama.pid) -or $listener.OwningProcess -ne [int](Get-Content data/ollama.pid) -or (Get-Process -Id $listener.OwningProcess).Path -ne $Ollama) { throw 'Port 11439 occupied by another service' }
} else {
    $proc=Start-Process $Ollama -ArgumentList serve -WindowStyle Hidden -PassThru -RedirectStandardError data/ollama.log -RedirectStandardOutput data/ollama.out
    Start-Sleep 2
    if ($proc.HasExited) {throw 'Check data/ollama.log'}
    $proc.Id|Set-Content data/ollama.pid
}
if ($Pull) { & $Ollama pull qwen2.5-coder:14b; if ($LASTEXITCODE) {throw 'Download failed'} }
& $Ollama list
