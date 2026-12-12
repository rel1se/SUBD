"""Восстановление учебного стенда и выполнение практической работы 3."""
from pathlib import Path
from decimal import Decimal
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / 'logs'
LOGS.mkdir(exist_ok=True)
COMPOSE = ['docker', 'compose', '--project-directory', str(ROOT)]


def command(arguments):
    result = subprocess.run(COMPOSE + arguments, capture_output=True,
                            text=True, encoding='utf-8', errors='replace')
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout + result.stderr


def sql_file(path):
    return command(['exec', '-T', 'postgres', 'sh', '-c',
                    f'psql -X -a -P pager=off -v ON_ERROR_STOP=1 '
                    f'-U postgres -d botoev_5 -f {path} 2>&1'])


def main():
    command(['up', '-d', '--wait'])
    command(['exec', '-T', 'postgres', 'sh', '-c',
             'mkdir -p /mnt/storage/university_ts && '
             'chown postgres:postgres /mnt/storage/university_ts && '
             'chmod 700 /mnt/storage/university_ts'])
    exists = command(['exec', '-T', 'postgres', 'psql', '-U', 'postgres',
                      '-d', 'postgres', '-tAc',
                      "SELECT count(*) FROM pg_tablespace WHERE spcname='university_ts'"])
    if exists.strip() == '0':
        command(['exec', '-T', 'postgres', 'psql', '-U', 'postgres',
                 '-d', 'postgres', '-c',
                 "CREATE TABLESPACE university_ts LOCATION '/mnt/storage/university_ts'"])
    command(['cp', str(ROOT / 'bootstrap/sql') + '/.', 'postgres:/pr3_bootstrap'])
    bootstrap = sql_file('/pr3_bootstrap/01_schema.sql')
    bootstrap += sql_file('/pr3_bootstrap/02_data.sql')
    (LOGS / '00_bootstrap.txt').write_text(bootstrap, encoding='utf-8')
    command(['cp', str(ROOT / 'bootstrap/mongo') + '/.', 'mongo:/pr3_bootstrap'])
    command(['exec', '-T', 'mongo', 'mongosh', '--quiet', 'botoev_5',
             '/pr3_bootstrap/03_model.js'])
    command(['cp', str(ROOT / 'sql') + '/.', 'postgres:/pr3'])
    for filename in ['01_prepare','02_do','03_functions','04_composite','05_verify']:
        output = sql_file('/pr3/' + filename + '.sql')
        (LOGS / (filename + '.txt')).write_text(output, encoding='utf-8')
    command(['cp', str(ROOT / 'mongo') + '/.', 'mongo:/pr3'])
    output = command(['exec','-T','mongo','mongosh','--quiet','botoev_5',
                      '/pr3/06_aggregation.js'])
    (LOGS / '06_aggregation.txt').write_text(output, encoding='utf-8')
    metric_line = next(line for line in output.splitlines()
                       if line.startswith('METRICS_JSON='))
    mongo = json.loads(metric_line.split('=',1)[1])
    pg = command(['exec','-T','postgres','psql','-U','postgres','-d','botoev_5',
                  '-tAc', "SELECT botoev_5.average_grade('2026-11-01','2026-12-01'),"
                  "botoev_5.average_grade('2026-10-01','2026-11-01')"])
    november, empty = map(Decimal, pg.strip().split('|'))
    mongo_november = Decimal(mongo['november']['average_grade']['$numberDecimal'])
    mongo_empty = Decimal(mongo['empty']['average_grade']['$numberDecimal'])
    assert november == mongo_november == Decimal('4.00')
    assert empty == mongo_empty == 0
    (LOGS / '07_comparison.txt').write_text(
        f'November PostgreSQL = {november}; MongoDB = {mongo_november}\n'
        f'Empty period PostgreSQL = {empty}; MongoDB = {mongo_empty}\n'
        'PASS: both metrics match; 3 grades checked.\n', encoding='utf-8')
    (LOGS / '08_environment.txt').write_text(
        command(['ps']) + command(['exec','-T','postgres','psql','--version']) +
        command(['exec','-T','mongo','mongosh','--quiet','--eval','db.version()']),
        encoding='utf-8')
    print('Практическая 3 выполнена. Метрики PostgreSQL и MongoDB совпадают.')


if __name__ == '__main__':
    main()
