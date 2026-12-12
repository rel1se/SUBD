param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
docker compose up -d --wait
if ($LASTEXITCODE) { throw 'Не удалось запустить контейнеры' }
docker compose exec -T mongo mongosh --quiet --eval 'try { rs.status() } catch(e) { rs.initiate({_id:"rs0",members:[{_id:0,host:"localhost:27017"}]}) }'
if ($LASTEXITCODE) { throw 'Ошибка инициализации replica set' }
docker compose exec -T mongo mongosh --quiet --eval 'for(let i=0;i<60&&!db.hello().isWritablePrimary;i++) sleep(1000); if(!db.hello().isWritablePrimary) quit(1);'
if ($LASTEXITCODE) { throw 'MongoDB не перешла в PRIMARY' }
& $Python scripts/run_experiments.py
if ($LASTEXITCODE) { throw 'Проверка PostgreSQL завершилась с ошибкой' }
docker compose cp mongo mongo:/scripts
docker compose exec -T mongo mongosh --quiet botoev_5 /scripts/01_experiment.js
if ($LASTEXITCODE) { throw 'Проверка MongoDB завершилась с ошибкой' }
Write-Host 'Практическая выполнена. Исходные протоколы отчёта находятся в logs, повторные опыты PostgreSQL — в runs.'
