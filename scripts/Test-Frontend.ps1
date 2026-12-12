. "$PSScriptRoot/Common.ps1"
Push-Location (Join-Path $ProjectRoot 'frontend')
try { Invoke-Checked 'npm.cmd' @('test') }
finally { Pop-Location }
