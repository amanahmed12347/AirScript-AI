param([switch]$Browser, [switch]$Audit)
. "$PSScriptRoot/Common.ps1"
Confirm-Environment
Push-Location $ProjectRoot
try {
    New-Item -Force -ItemType Directory '.local' | Out-Null
    Invoke-Checked $Python @('-m','ruff','check','backend','scripts')
    Invoke-Checked $Python @('backend/manage.py','check')
    Invoke-Checked $Python @('backend/manage.py','spectacular','--validate','--fail-on-warn','--file','.local/schema.yaml')
    & "$PSScriptRoot/Test-Backend.ps1"
    if ($Audit) { Invoke-Checked $Python @('-m','pip_audit','--strict') }
    Push-Location frontend
    try {
        foreach ($task in @('typecheck','lint','test','build')) { Invoke-Checked 'npm.cmd' @('run',$task) }
        if ($Audit) { Invoke-Checked 'npm.cmd' @('audit') }
        if ($Browser) { Invoke-Checked 'npm.cmd' @('run','test:e2e') }
    } finally { Pop-Location }
} finally { Pop-Location }
