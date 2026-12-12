param([switch]$Offline)
. "$PSScriptRoot/Common.ps1"
$Uv = if (Test-Path -LiteralPath $LocalUv) { $LocalUv } else { (Get-Command uv -ErrorAction SilentlyContinue).Source }
if (!$Uv) { throw 'Install uv from https://docs.astral.sh/uv/getting-started/installation/ first.' }
$offlineFlag = if ($Offline) { @('--offline') } else { @() }
Push-Location $ProjectRoot
try {
    if (!$env:UV_PYTHON_INSTALL_DIR -and (Test-Path '.local/python')) {
        $env:UV_PYTHON_INSTALL_DIR = Join-Path $ProjectRoot '.local/python'
    }
    if (!(Test-Path -LiteralPath $Python)) {
        Invoke-Checked $Uv (@('venv', '--python', '3.12.16', '.venv') + $offlineFlag)
    }
    Invoke-Checked $Uv (@('pip', 'sync', '--require-hashes', '--only-binary', ':all:', '--python', $Python,
        'backend/requirements/dev.lock') + $offlineFlag)
    if (!(Test-Path '.env')) { Copy-Item -LiteralPath '.env.example' -Destination '.env' }
    Push-Location frontend
    try {
        $npmArgs = @('ci', '--no-audit')
        if ($Offline) { $npmArgs += '--offline' }
        Invoke-Checked 'npm.cmd' $npmArgs
    } finally { Pop-Location }
} finally { Pop-Location }
