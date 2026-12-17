Set-Location "$PSScriptRoot\.."
.\.venv\Scripts\python.exe backend/benchmark.py
exit $LASTEXITCODE
