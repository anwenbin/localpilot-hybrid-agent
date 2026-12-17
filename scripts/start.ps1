$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot\.."
if (Test-Path .runtime) {
    $old = (Get-Content .runtime) -split ' '
    if (Get-Process -Id $old[0] -ErrorAction SilentlyContinue) { throw "Check existing PID $($old[0])" }
}
if (Test-Path data/ollama.pid) { $env:LP_EXTRA_OLLAMA="1" }
$p = Start-Process .\.venv\Scripts\python.exe -ArgumentList 'backend/serve.py' -WindowStyle Hidden -RedirectStandardError gateway.log -PassThru
foreach ($i in 1..60) {
    Start-Sleep -Milliseconds 250
    if ($p.HasExited) { Get-Content gateway.log; throw 'Startup failed' }
    if (Test-Path .runtime) {
        $info = (Get-Content .runtime) -split ' '
        $url = "http://127.0.0.1:$($info[1])"
        try { if ((Invoke-RestMethod "$url/health" -TimeoutSec 2).version -eq '0.5.0') { Write-Output $url; return } } catch {}
    }
}
throw 'Health check timed out'


