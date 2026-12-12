$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $ProjectRoot '.venv/Scripts/python.exe'
$LocalUv = Join-Path $ProjectRoot '.local/tools/uv.exe'

function Invoke-Checked {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program exited with code $LASTEXITCODE." }
}

function Confirm-Environment {
    if (!(Test-Path -LiteralPath $Python)) { throw 'Run scripts/Setup.ps1 first.' }
}
