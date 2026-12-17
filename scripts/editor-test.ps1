Set-Location "$PSScriptRoot\.."
$started=Get-Date
code --new-window --disable-workspace-trust --disable-extensions --disable-telemetry --user-data-dir "$pwd\data\test-profile" --extensions-dir "$pwd\data\test-extensions" --extensionDevelopmentPath="$pwd\vscode-extension" --extensionTestsPath="$pwd\scripts\editor-test.js" --wait "$pwd"
if($LASTEXITCODE -or !(Test-Path data/editor-test.txt) -or (Get-Item data/editor-test.txt).LastWriteTime -lt $started){throw 'Editor test did not finish'}
Get-Content data/editor-test.txt -Encoding utf8

