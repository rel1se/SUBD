import json
import os
import sys
import psycopg
from pymongo import MongoClient
from pymongo.errors import PyMongoError


def main():
    failed = False
    pg_default = ('host=127.0.0.1 port=55436 dbname=botoev_5 '
                  'user=postgres password=pr2_local_password')
    try:
        with psycopg.connect(os.getenv('PG_DSN', pg_default),
                             connect_timeout=3) as conn:
            with conn.cursor() as cur:
                cur.execute('SELECT s.full_name,g.name '
                            'FROM botoev_5.students s '
                            'JOIN botoev_5.student_groups g ON g.id=s.group_id '
                            'ORDER BY s.id')
                print('PostgreSQL', json.dumps(cur.fetchall(), ensure_ascii=False))
    except psycopg.Error as exc:
        failed = True
        print('PostgreSQL ERROR', type(exc).__name__, str(exc).splitlines()[0])
    client = None
    try:
        client = MongoClient(
            os.getenv('MONGO_URI', 'mongodb://127.0.0.1:27026'),
            serverSelectionTimeoutMS=2000, connectTimeoutMS=2000)
        client.admin.command('ping')
        projection = {'_id': 0, 'full_name': 1, 'group_id': 1}
        rows = list(client.botoev_5.students.find({}, projection).sort('_id'))
        print('MongoDB', json.dumps(rows, ensure_ascii=False))
    except PyMongoError as exc:
        failed = True
        reason = str(exc).split(', Timeout:')[0][:220]
        print('MongoDB ERROR', type(exc).__name__, reason)
    finally:
        if client is not None:
            client.close()
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
