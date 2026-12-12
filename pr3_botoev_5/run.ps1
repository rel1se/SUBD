param([string]$Python='python')
$ErrorActionPreference='Stop'
& $Python (Join-Path $PSScriptRoot 'scripts/run.py')
if($LASTEXITCODE){throw 'Практическая работа 3 завершилась с ошибкой'}
