. "$PSScriptRoot/Common.ps1"
Confirm-Environment
Invoke-Checked $Python @((Join-Path $ProjectRoot 'backend/manage.py'), 'migrate')
