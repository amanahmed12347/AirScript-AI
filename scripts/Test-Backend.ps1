param([switch]$ReuseDatabase)
. "$PSScriptRoot/Common.ps1"
Confirm-Environment
$testSecretFile = Join-Path $ProjectRoot '.local/mysql-test-password.txt'
if (!$env:MYSQL_TEST_PASSWORD -and (Test-Path -LiteralPath $testSecretFile)) {
    $env:MYSQL_TEST_PASSWORD = (Get-Content -Raw -LiteralPath $testSecretFile).Trim()
}
$testArgs = @('-m', 'pytest')
if ($ReuseDatabase) { $testArgs += '--reuse-db' }
Push-Location (Join-Path $ProjectRoot 'backend')
try { Invoke-Checked $Python $testArgs }
finally { Pop-Location }
