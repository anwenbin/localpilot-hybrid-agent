param([switch]$CheckOnly)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\.."
function Get-PilotEndpoint([int]$Port,[string]$Route) {
    try { return Invoke-RestMethod -Uri "http://127.0.0.1:$Port/$Route" -TimeoutSec 3 }
    catch { return $null }
}
if (!(Test-Path .venv\Scripts\python.exe)) {throw 'Run scripts/setup.ps1 first.'}
$local=$null
if(Test-Path data/runtime.json) {
    $local=Get-Content data/runtime.json -Raw -Encoding utf8 | ConvertFrom-Json
}
if(!(Get-PilotEndpoint 11434 'api/version')){
    if($CheckOnly){throw 'Primary Ollama is offline.'}
    if(!$local){throw 'Start Ollama on 127.0.0.1:11434 first.'}
    if(!(Test-Path -LiteralPath $local.models -PathType Container) -or !(Test-Path -LiteralPath $local.exe -PathType Leaf)){
        throw 'Check your local Ollama paths in data/runtime.json.'
    }
    $env:OLLAMA_HOST='127.0.0.1:11434'
    $env:OLLAMA_MODELS=$local.models
    $env:OLLAMA_NO_CLOUD='1'
    $env:OLLAMA_CONTEXT_LENGTH='4096'
    $env:OLLAMA_NUM_PARALLEL='1'
    $env:OLLAMA_MAX_LOADED_MODELS='1'
    $env:OLLAMA_KEEP_ALIVE='60s'
    Start-Process -FilePath $local.exe -ArgumentList 'serve' -WindowStyle Hidden -RedirectStandardOutput data/primary.out -RedirectStandardError data/primary.log
    foreach($i in 1..10){
        Start-Sleep -Milliseconds 500
        if(Get-PilotEndpoint 11434 'api/version'){break}
    }
    if(!(Get-PilotEndpoint 11434 'api/version')){throw 'Check data/primary.log'}
}
if(!$CheckOnly -and $local -and (Test-Path data/models) -and !(Get-PilotEndpoint 11439 'api/version')){
    & "$PSScriptRoot\large.ps1" -Ollama $local.exe
}
$live=$false
if(Test-Path .runtime){
    $info=(Get-Content .runtime -Raw).Trim() -split ' '
    if($info.Length -eq 2){
        $port=[int]$info[1]
        $live=(Get-PilotEndpoint $port 'health').version -eq '0.5.0'
    }
}
if(!$live){
    if($CheckOnly){throw 'Gateway offline.'}
    & "$PSScriptRoot\start.ps1"
    $port=[int]((Get-Content .runtime) -split ' ')[1]
}
if($port -ne 18080){Write-Warning "Set localpilot.port to $port in VS Code and reload."}
$models=Get-PilotEndpoint $port 'v1/models'
if(!$models.data){throw 'Gateway returned no models.'}
Write-Host "Ready: http://127.0.0.1:$port  $($models.data.id -join ', ')"
if(!$CheckOnly -and (Get-Command code -ErrorAction SilentlyContinue)){ & code . }

