Set-Location "$PSScriptRoot\.."
code --new-window --disable-extensions --disable-telemetry --user-data-dir "$pwd\data\test-profile" --extensions-dir "$pwd\data\test-extensions" --extensionDevelopmentPath="$pwd\vscode-extension" --extensionTestsPath="$pwd\scripts\editor-test.js" --wait
exit $LASTEXITCODE
