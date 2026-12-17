Set-Location "$PSScriptRoot\.."
$info = (Get-Content .runtime -ErrorAction Stop) -split ' '
$proc = Get-CimInstance Win32_Process -Filter "ProcessId=$([int]$info[0])"
if ($proc.CommandLine.Trim() -ne ('"' + (Resolve-Path .\.venv\Scripts\python.exe).Path + '" backend/serve.py')) { throw 'Process identity mismatch' }
Stop-Process -Id $proc.ProcessId -ErrorAction Stop
Remove-Item -LiteralPath .runtime
