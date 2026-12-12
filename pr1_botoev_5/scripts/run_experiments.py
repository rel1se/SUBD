"""Воспроизводимые опыты в двух настоящих процессах psql."""
from pathlib import Path
import json
import queue
import subprocess
import threading
import time
import uuid
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / 'logs'
if (LOGS / '03_read_committed.txt').exists():
    LOGS = ROOT / 'runs' / datetime.now().strftime('%Y%m%d_%H%M%S')
LOGS.mkdir(parents=True, exist_ok=True)
COMPOSE = ['docker', 'compose', '--project-directory', str(ROOT)]


def command(args, *, check=True):
    result = subprocess.run(COMPOSE + args, capture_output=True, text=True,
                            encoding='utf-8', errors='replace')
    if check and result.returncode:
        raise RuntimeError(result.stderr + result.stdout)
    return result.stdout + result.stderr


class Psql:
    def __init__(self, name):
        self.name = name
        self.output = queue.Queue()
        self.process = subprocess.Popen(
            COMPOSE + ['exec', '-T', '-e', 'PGAPPNAME=pr1_' + name,
                       'postgres', 'sh', '-c',
                       'exec psql -X -a -P pager=off -U postgres -d botoev_5 2>&1'],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding='utf-8', errors='replace', bufsize=1)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for line in self.process.stdout:
            self.output.put(line)

    def send(self, sql):
        marker = 'DONE_' + uuid.uuid4().hex
        self.process.stdin.write(sql + '\n\\echo ' + marker + '\n')
        self.process.stdin.flush()
        return marker

    def collect(self, marker):
        lines = []
        while True:
            line = self.output.get(timeout=60)
            if line.strip() == marker:
                break
            if not line.startswith('\\echo DONE_'):
                lines.append(line)
        return ''.join(lines)

    def run(self, sql):
        return self.collect(self.send(sql))

    def close(self):
        self.process.stdin.write('\\q\n')
        self.process.stdin.flush()
        self.process.wait(timeout=15)


def main():
    command(['cp', str(ROOT / 'sql'), 'postgres:/scripts'])
    (LOGS / '01_start.txt').write_text(
        '$ docker compose ps\n' + command(['ps']) +
        '\n$ docker compose exec -T postgres psql --version\n' +
        command(['exec', '-T', 'postgres', 'psql', '--version']) +
        '\n$ docker compose exec -T mongo mongosh --version\n' +
        command(['exec', '-T', 'mongo', 'mongosh', '--version']), encoding='utf-8')
    (LOGS / '02_schema.txt').write_text(
        '$ docker compose exec -T postgres psql -U postgres -d botoev_5 -f /scripts/01_schema.sql\n' +
        command(['exec', '-T', 'postgres', 'psql', '-U', 'postgres', '-d',
                 'botoev_5', '-f', '/scripts/01_schema.sql']), encoding='utf-8')
    a, b = Psql('A'), Psql('B')
    for s in (a, b):
        s.run('\\set VERBOSITY verbose\nSET statement_timeout = \'30s\';')
    chunks = []

    def step(s, sql):
        out = s.run(sql)
        chunks.append('Сессия ' + s.name + '\n' + out)
        return out

    def save(name):
        (LOGS / name).write_text('\n'.join(chunks), encoding='utf-8')
        chunks.clear()

    step(a, "UPDATE students SET status='active' WHERE id IN (1,2,3);")
    step(a, "BEGIN ISOLATION LEVEL READ COMMITTED;\nSELECT status FROM students WHERE id=1;")
    step(b, "BEGIN;\nUPDATE students SET status='academic_leave' WHERE id=1;")
    before = step(a, 'SELECT status FROM students WHERE id=1;')
    assert 'active' in before and 'academic_leave' not in before
    step(b, 'COMMIT;')
    after = step(a, 'SELECT status FROM students WHERE id=1;\nCOMMIT;')
    assert 'academic_leave' in after
    save('03_read_committed.txt')

    step(a, 'BEGIN ISOLATION LEVEL REPEATABLE READ;\nSELECT status FROM students WHERE id=1;')
    step(b, "BEGIN;\nUPDATE students SET status='active' WHERE id=1;\nCOMMIT;")
    repeat = step(a, 'SELECT status FROM students WHERE id=1;\nCOMMIT;')
    assert 'academic_leave' in repeat
    step(a, 'SELECT status FROM students WHERE id=1;')
    save('04_repeatable_read.txt')

    step(a, 'BEGIN ISOLATION LEVEL SERIALIZABLE;\nSELECT status FROM students WHERE id=2;')
    step(b, 'BEGIN ISOLATION LEVEL SERIALIZABLE;\nSELECT status FROM students WHERE id=2;')
    step(a, "UPDATE students SET status='academic_leave' WHERE id=2;")
    marker = b.send("UPDATE students SET status='graduated' WHERE id=2;")
    time.sleep(0.5)
    step(a, 'COMMIT;')
    failure = b.collect(marker)
    chunks.append('Сессия B (ожидание UPDATE завершилось после COMMIT сессии A)\n' + failure)
    assert '40001' in failure and 'could not serialize' in failure
    step(b, '\\echo SQLSTATE=:SQLSTATE\nROLLBACK;')
    save('05_serializable.txt')

    step(a, "BEGIN;\nUPDATE students SET status='academic_leave' WHERE id=3;")
    step(b, "SELECT application_name,state,wait_event_type,wait_event,\n"
         "left(query,85) AS query FROM pg_stat_activity\n"
         "WHERE application_name IN ('pr1_A','pr1_B') ORDER BY application_name;")
    step(b, "SELECT locktype,relation::regclass,mode,granted FROM pg_locks\n"
         "WHERE pid=(SELECT pid FROM pg_stat_activity WHERE application_name='pr1_A')\n"
         "ORDER BY locktype,mode;")
    marker = b.send("BEGIN;\nUPDATE students SET status='graduated' WHERE id=3;")
    time.sleep(0.5)
    step(a, "SELECT application_name,state,wait_event_type,wait_event,\n"
         "pg_blocking_pids(pid) AS blockers FROM pg_stat_activity\n"
         "WHERE application_name IN ('pr1_A','pr1_B') ORDER BY application_name;")
    step(a, "SELECT a.application_name,l.locktype,l.mode,l.granted\n"
         "FROM pg_locks l JOIN pg_stat_activity a USING(pid)\n"
         "WHERE a.application_name IN ('pr1_A','pr1_B') AND l.locktype IN ('tuple','transactionid')\n"
         "ORDER BY a.application_name,l.granted,l.locktype;")
    step(a, 'ROLLBACK;')
    chunks.append('Сессия B\n' + b.collect(marker))
    step(b, 'ROLLBACK;')
    save('06_locks.txt')

    step(a, 'SELECT xmin,xmax,id,full_name,status FROM students WHERE id IN (1,2,3);')
    step(a, 'VACUUM (ANALYZE) students;')
    save('07_versions.txt')
    step(a, 'SELECT count(*),sum(grade) FROM grade_sheets;')
    step(a, "SELECT c.relname,count(*) AS cached_pages,\n"
         "count(*) FILTER (WHERE b.isdirty) AS dirty_pages\n"
         "FROM pg_buffercache b JOIN pg_class c\n"
         "ON b.relfilenode=pg_relation_filenode(c.oid)\n"
         "AND b.reltablespace=COALESCE(NULLIF(c.reltablespace,0),\n"
         "(SELECT dattablespace FROM pg_database WHERE datname=current_database()))\n"
         "WHERE b.reldatabase=(SELECT oid FROM pg_database WHERE datname=current_database())\n"
         "AND b.relforknumber=0 AND c.relname IN ('students','grade_sheets')\n"
         "GROUP BY c.relname ORDER BY c.relname;")
    step(a, 'SELECT * FROM pg_stat_bgwriter;')
    save('08_cache.txt')
    step(a, 'SHOW data_directory;\nSELECT pg_current_wal_lsn();')
    chunks.append('$ docker compose exec -T postgres ls -lh /var/lib/postgresql/data/pg_wal\n' +
                  command(['exec','-T','postgres','ls','-lh','/var/lib/postgresql/data/pg_wal']))
    stats = ("SELECT pg_stat_clear_snapshot();\n"
             "SELECT buffers_clean,maxwritten_clean,buffers_alloc FROM pg_stat_bgwriter;\n"
             "SELECT num_timed,num_requested,buffers_written FROM pg_stat_checkpointer;\n"
             "SELECT wal_records,wal_fpi,wal_bytes FROM pg_stat_wal;")
    step(a, stats)
    step(b, 'UPDATE grade_sheets SET grade=CASE WHEN grade=5 THEN 4 ELSE 5 END;\nSELECT pg_stat_force_next_flush();')
    time.sleep(1.1)
    step(a, 'CHECKPOINT;')
    time.sleep(1.1)
    step(a, stats + '\nSELECT pg_current_wal_lsn();')
    save('09_wal.txt')
    a.close()
    b.close()
    print('Все опыты PostgreSQL выполнены. Условия RC, RR и SQLSTATE 40001 проверены.')


if __name__ == '__main__':
    main()
