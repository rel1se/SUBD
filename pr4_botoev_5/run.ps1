param([string]$Python='python')
$ErrorActionPreference='Stop'
$env:PYTHONIOENCODING='utf-8'
& $Python (Join-Path $PSScriptRoot 'scripts/run.py')
if($LASTEXITCODE){throw 'Практическая работа 4 завершилась с ошибкой'}
