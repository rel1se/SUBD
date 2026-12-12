"""Восстановление учебного стенда и выполнение практической работы 4."""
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
    command(['cp', str(ROOT / 'bootstrap/sql') + '/.', 'postgres:/pr4_bootstrap'])
    bootstrap = sql_file('/pr4_bootstrap/01_schema.sql')
    bootstrap += sql_file('/pr4_bootstrap/02_data.sql')
    bootstrap += sql_file('/pr4_bootstrap/03_prepare.sql')
    (LOGS / '00_bootstrap.txt').write_text(bootstrap, encoding='utf-8')
    command(['cp', str(ROOT / 'bootstrap/mongo') + '/.', 'mongo:/pr4_bootstrap'])
    command(['exec', '-T', 'mongo', 'mongosh', '--quiet', 'botoev_5',
             '/pr4_bootstrap/03_model.js'])
    command(['cp', str(ROOT / 'sql') + '/.', 'postgres:/pr4'])
    for filename in ['01_history','02_card','03_cursors','04_dynamic','05_arrays','06_verify']:
        output = sql_file('/pr4/' + filename + '.sql')
        (LOGS / (filename + '.txt')).write_text(output, encoding='utf-8')
    command(['cp', str(ROOT / 'mongo') + '/.', 'mongo:/pr4'])
    output = command(['exec','-T','mongo','mongosh','--quiet','botoev_5',
                      '/pr4/07_arrays.js'])
    (LOGS / '07_mongo_arrays.txt').write_text(output, encoding='utf-8')
    (LOGS / '08_environment.txt').write_text(
        command(['ps']) + command(['exec','-T','postgres','psql','--version']) +
        command(['exec','-T','mongo','mongosh','--quiet','--eval','db.version()']),
        encoding='utf-8')
    print('Практическая 4 выполнена. Курсоры, динамический SQL и массивы проверены.')


if __name__ == '__main__':
    main()
