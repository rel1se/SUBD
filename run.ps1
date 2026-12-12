param([Parameter(Mandatory=$true)][ValidateSet(1,2,3,4,5)][int]$Work,[string]$Python='python')
$ErrorActionPreference='Stop'
if(Test-Path -LiteralPath $Python){$Python=(Resolve-Path -LiteralPath $Python).Path}
$workRoot=Join-Path $PSScriptRoot "pr${Work}_botoev_5"
Push-Location $workRoot
try { & (Join-Path $workRoot 'run.ps1') -Python $Python } finally { Pop-Location }
