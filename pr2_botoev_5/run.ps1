param([string]$Python='python')
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
docker compose up -d --wait
if($LASTEXITCODE){throw 'Docker startup failed'}
docker compose exec -T postgres sh -c 'mkdir -p /mnt/storage/university_ts && chown postgres:postgres /mnt/storage/university_ts && chmod 700 /mnt/storage/university_ts'
$exists=docker compose exec -T postgres psql -U postgres -d postgres -tAc "SELECT count(*) FROM pg_tablespace WHERE spcname='university_ts'"
if($exists.Trim() -eq '0'){
 docker compose exec -T postgres psql -U postgres -d postgres -c "CREATE TABLESPACE university_ts LOCATION '/mnt/storage/university_ts'"
 if($LASTEXITCODE){throw 'Tablespace creation failed'}
}
docker compose cp sql/. postgres:/scripts
docker compose exec -T postgres psql -U postgres -d botoev_5 -f /scripts/01_schema.sql
if($LASTEXITCODE){throw 'Schema creation failed'}
docker compose exec -T postgres psql -U postgres -d botoev_5 -f /scripts/02_data.sql
if($LASTEXITCODE){throw 'SQL data load failed'}
docker compose cp mongo/. mongo:/scripts
docker compose exec -T mongo mongosh --quiet botoev_5 /scripts/03_model.js
if($LASTEXITCODE){throw 'MongoDB load failed'}
& $Python client/read_university.py
if($LASTEXITCODE){throw 'Client verification failed'}
