$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\.."
# Only the two reviewed, version-controlled examples. Do not auto-discover future drafts.
.\.venv\Scripts\python.exe -m pytest --import-mode=importlib -q backend/tests tests/localpilot-0784b532 tests/localpilot-1f96ed8c
if($LASTEXITCODE){exit $LASTEXITCODE}
.\.venv\Scripts\node.exe --test scripts/files-test.js scripts/workspace-test.js
exit $LASTEXITCODE

