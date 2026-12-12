. "$PSScriptRoot/Common.ps1"
Confirm-Environment
Invoke-Checked $Python @((Join-Path $ProjectRoot 'backend/manage.py'), 'runserver', '127.0.0.1:8000')
