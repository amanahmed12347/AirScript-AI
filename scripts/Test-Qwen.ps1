param([string]$ModelPath, [switch]$Install, [switch]$RecordEvidence)
. "$PSScriptRoot/Common.ps1"
Push-Location $ProjectRoot
try {
    $runtime = Join-Path $ProjectRoot '.local/qwen-venv/Scripts/python.exe'
    if ($Install) {
        $Uv = if (Test-Path -LiteralPath $LocalUv) { $LocalUv } else { (Get-Command uv).Source }
        if (!$env:UV_PYTHON_INSTALL_DIR -and (Test-Path '.local/python')) { $env:UV_PYTHON_INSTALL_DIR = Join-Path $ProjectRoot '.local/python' }
        if (!(Test-Path -LiteralPath $runtime)) {
            Invoke-Checked $Uv @('venv','--python','3.12.16','.local/qwen-venv')
        }
        Invoke-Checked $Uv @('pip','sync','--require-hashes','--only-binary',':all:',
            '--python',$runtime,'backend/requirements/qwen-smoke.lock')
    }
    if (!(Test-Path -LiteralPath $runtime)) { throw 'Run Test-Qwen.ps1 -Install to prepare the isolated CPU runtime.' }
    if ($ModelPath) { $env:QWEN_MODEL_PATH = $ModelPath }
    $smokeArgs = @('scripts/qwen_smoke.py')
    if ($RecordEvidence) { $smokeArgs += @('--evidence','.local/qwen-smoke-verified.json') }
    Invoke-Checked $runtime $smokeArgs
} finally { Pop-Location }
