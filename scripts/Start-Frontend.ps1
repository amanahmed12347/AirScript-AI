param([ValidateRange(1, 65535)][int]$Port = 5173)
. "$PSScriptRoot/Common.ps1"
$env:AIRSCRIPT_FRONTEND_PORT = "$Port"
Push-Location (Join-Path $ProjectRoot 'frontend')
try { Invoke-Checked 'npm.cmd' @('run','dev') }
finally { Pop-Location }
