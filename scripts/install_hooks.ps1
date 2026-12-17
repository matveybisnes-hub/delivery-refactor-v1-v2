$HookPath = ".git/hooks/pre-commit"
$HookContent = @"
#!/usr/bin/env bash
set -euo pipefail

echo "Running Quality Gate: ruff check, ruff format --check, pytest..."
ruff check src tests
ruff format --check src tests
pytest
echo "Quality Gate passed!"
"@
$Utf8NoBom = New-Object System.Text.UTF8Encoding -ArgumentList $false
[System.IO.File]::WriteAllText(
    $HookPath,
    $HookContent.Replace("`r`n", "`n"),
    $Utf8NoBom
)
Write-Host "Installed $HookPath"
