"""Самостоятельное развёртывание и проверки ПР5. Внешние Python-пакеты не нужны."""
from pathlib import Path
import subprocess,json

ROOT=Path(__file__).resolve().parents[1]
LOGS=ROOT/'logs'
COMPOSE=['docker','compose','--project-directory',str(ROOT)]

def command(args):
    result=subprocess.run(COMPOSE+args,capture_output=True,text=True,
                          encoding='utf-8',errors='replace')
    if result.returncode:
        raise RuntimeError(result.stdout+result.stderr)
    return result.stdout+result.stderr

def sql(path,user='postgres',password=None):
    args=['exec','-T']
    if password:args+=['-e','PGPASSWORD='+password]
    args+=['postgres','psql','-X','-a','-P','pager=off','-v','ON_ERROR_STOP=1',
           '-U',user,'-d','botoev_5']
    if password:args+=['-h','127.0.0.1']
    return command(args+['-f',path])

def mongo(path,user='pr5_admin',password='pr5_admin_password',auth='admin'):
    return command(['exec','-T','mongo','mongosh','--quiet','botoev_5',
                    '--username',user,'--password',password,
                    '--authenticationDatabase',auth,'--file',path])

def main():
    LOGS.mkdir(exist_ok=True)
    (LOGS/'00_start.txt').write_text(command(['up','-d','--wait'])+command(['ps']),encoding='utf-8')
    command(['exec','-T','postgres','sh','-c',
             'mkdir -p /mnt/storage/university_ts && chown postgres:postgres /mnt/storage/university_ts && chmod 700 /mnt/storage/university_ts'])
    count=command(['exec','-T','postgres','psql','-U','postgres','-d','postgres','-tAc',
                   "SELECT count(*) FROM pg_tablespace WHERE spcname='university_ts'"])
    if count.strip()=='0':
        command(['exec','-T','postgres','psql','-U','postgres','-d','postgres','-c',
                 "CREATE TABLESPACE university_ts LOCATION '/mnt/storage/university_ts'"])
    command(['cp',str(ROOT/'bootstrap/sql')+'/.','postgres:/pr5_bootstrap'])
    output=''
    for path in sorted((ROOT/'bootstrap/sql').glob('*.sql')):
        output+=sql('/pr5_bootstrap/'+path.name)
    (LOGS/'01_bootstrap.txt').write_text(output,encoding='utf-8')
    command(['cp',str(ROOT/'bootstrap/mongo')+'/.','mongo:/pr5_bootstrap'])
    output=''
    for path in sorted((ROOT/'bootstrap/mongo').glob('*.js')):
        output+=mongo('/pr5_bootstrap/'+path.name)
    (LOGS/'02_mongo_bootstrap.txt').write_text(output,encoding='utf-8')
    command(['cp',str(ROOT/'sql')+'/.','postgres:/pr5'])
    for stem in ['01_exceptions','02_business_rule','03_triggers','04_debug_bug',
                 '05_debug_fix','06_roles','07_verify','10_exception_details','11_grant_evidence']:
        (LOGS/(stem+'.txt')).write_text(sql('/pr5/'+stem+'.sql'),encoding='utf-8')
    (LOGS/'08_reader_test.txt').write_text(
        sql('/pr5/08_reader_test.sql','botoev_reader','pr5_reader_password'),encoding='utf-8')
    (LOGS/'09_editor_test.txt').write_text(
        sql('/pr5/09_editor_test.sql','botoev_editor','pr5_editor_password'),encoding='utf-8')
    command(['cp',str(ROOT/'mongo')+'/.','mongo:/pr5'])
    (LOGS/'10_mongo_users.txt').write_text(mongo('/pr5/01_users.js'),encoding='utf-8')
    (LOGS/'11_mongo_reader.txt').write_text(
        mongo('/pr5/02_reader_test.js','botoev_reader','pr5_reader_password','botoev_5'),encoding='utf-8')
    (LOGS/'12_mongo_writer.txt').write_text(
        mongo('/pr5/03_writer_test.js','botoev_writer','pr5_writer_password','botoev_5'),encoding='utf-8')
    # Prove that the anonymous connection cannot read documents while authorization is on.
    anonymous=command(['exec','-T','mongo','mongosh','--quiet','botoev_5','--eval',
        "try { db.students.countDocuments(); throw Error('Anonymous read allowed'); } catch(e) { if(e.code!==13)throw e; print('PASS: anonymous read denied, code 13'); }"])
    (LOGS/'13_mongo_anonymous.txt').write_text(anonymous,encoding='utf-8')
    (LOGS/'14_mongo_grants.txt').write_text(mongo('/pr5/04_grant_evidence.js'),encoding='utf-8')
    details=command(['exec','-T','postgres','psql','-X','-A','-t','-U','postgres','-d','botoev_5','-c','SELECT json_agg(t) FROM botoev_5.exception_details_demo() t;'])
    (LOGS/'15_exception_details.json').write_text(json.dumps(json.loads(details),ensure_ascii=False,indent=2),encoding='utf-8')
    print('ПР5 выполнена: исключения, триггеры, исправление ошибки, RLS и роли MongoDB проверены.')

if __name__=='__main__':main()
