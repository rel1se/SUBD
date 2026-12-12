"""Сборка отчёта штатным генератором Whynot830/report-gen."""
from pathlib import Path
import sys
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reportgen.generator import build_report, h1, h2, p, table, fig, listing, refs


def protocol(filename):
    text = (ROOT / 'logs' / filename).read_text(encoding='utf-8-sig')
    return '\n'.join(line.rstrip() for line in text.splitlines() if line.strip())


blocks = [
    h1('Цель работы и задачи'),
    p('Практическая работа посвящена инструментарию и архитектуре PostgreSQL и MongoDB. Цель работы — освоить подключение к обеим СУБД и исследовать MVCC, уровни изоляции транзакций, буферный кэш и журналирование на данных университета.'),
    p('Выполнены вариант 5 «Университет (деканат)», развёртывание СУБД, подключение через psql, pgAdmin, DBeaver, mongosh и Compass, три опыта с изоляцией, наблюдение блокировок, анализ кэша и WAL, проверка механизмов MongoDB. В обеих СУБД используется база botoev_5.'),
    h1('Ход работы'),
    h2('Предметная область и окружение'),
    p('Деканат ведёт сведения о кафедрах, учебных группах, студентах, преподавателях, дисциплинах, ведомостях и расписании. Для наблюдения за изоляцией изменяется статус студента. Для измерения кэша и WAL в grade_sheets подготовлено 20 000 строк с оценками 30 студентов.'),
    table('Таблица 1 — Схема предметной области', ['Таблица','Содержание и связи'], [
        ['departments','Кафедры, уникальное наименование'],
        ['student_groups','Группы, внешний ключ на кафедру'],
        ['teachers','Преподаватели, внешний ключ на кафедру'],
        ['disciplines','Дисциплины, внешний ключ на кафедру'],
        ['students','Студенты, группа, статус active / academic_leave / graduated'],
        ['grade_sheets','Записи ведомостей, ссылки на студента, дисциплину и преподавателя, дата и оценка от 2 до 5'],
        ['timetable','Расписание, группа, дисциплина, преподаватель, время и аудитория. Время уникально для группы и преподавателя']]),
    p('Стенд запущен в Docker Compose. PostgreSQL доступен на 127.0.0.1:55435, MongoDB на 127.0.0.1:27025, pgAdmin на http://127.0.0.1:5055. Данные сохраняются в именованных томах. SQL и JavaScript копируются в контейнеры командой docker compose cp.'),
    listing('Листинг 1 — Проверка контейнеров и консольных клиентов',protocol('01_start.txt')),
    p('Использованы PostgreSQL 17.12 и MongoDB 8.0.38. MongoDB запущена с WiredTiger в одноузловом replica set rs0. Такая конфигурация позволяет проверить majority. Большинство в этом стенде составляет один узел, поэтому опыт проверяет параметры подтверждения и чтения на локальном сервере.'),
    h2('Создание баз и подключение клиентов'),
    p('База botoev_5 создаётся PostgreSQL при первичной инициализации тома через POSTGRES_DB. Скрипт sql/01_schema.sql создаёт семь таблиц, первичные и внешние ключи, ограничения и тестовые данные. В MongoDB база материализуется при первой записи в коллекции. Ведомость MongoDB хранит оценки во вложенном массиве entries.'),
    listing('Листинг 2 — Результат подготовки таблиц',protocol('02_schema.txt')),
    p('В psql используется docker compose exec -T postgres psql -U postgres -d botoev_5. В mongosh подключение выполняется командой docker compose exec -T mongo mongosh botoev_5. Графические клиенты подключены к тому же стенду.'),
    fig('screenshots/pgadmin.jpg','pgAdmin и результат SELECT из базы botoev_5',width_cm=9),
    fig('screenshots/dbeaver.jpg','Подключение DBeaver к базе botoev_5'),
    fig('screenshots/compass.jpg','Compass и коллекции базы botoev_5'),
    h2('Изоляция транзакций и MVCC'),
    p('Опыты выполнены в двух одновременно работающих процессах psql с именами приложений pr1_A и pr1_B. Скрипт scripts/run_experiments.py отправляет команды в нужном порядке, сохраняет вывод и автоматически проверяет ключевые результаты. Команды и ответы ниже взяты из протоколов выполненного запуска.'),
    p('READ COMMITTED. Сессия A читает active. Сессия B меняет значение на academic_leave в открытой транзакции. До COMMIT сессии B повторный SELECT сессии A возвращает active. После COMMIT следующий SELECT в той же транзакции A возвращает academic_leave. Для каждого оператора формируется новый снимок видимости.'),
    listing('Листинг 3 — READ COMMITTED в сессиях A и B',protocol('03_read_committed.txt')),
    p('REPEATABLE READ. Первый SELECT сессии A фиксирует снимок со значением academic_leave. Сессия B записывает active и выполняет COMMIT. Повторный SELECT сессии A сохраняет academic_leave. После завершения транзакции A новое чтение возвращает active.'),
    listing('Листинг 4 — REPEATABLE READ в сессиях A и B',protocol('04_repeatable_read.txt')),
    p('SERIALIZABLE. Обе сессии читают исходную строку id = 2. Сессия A обновляет её, UPDATE сессии B ожидает завершения A. После COMMIT сессии A сессия B получает SQLSTATE 40001 и завершает неуспешную транзакцию через ROLLBACK. Для повторения прикладной операции требуется повтор всей транзакции с новым снимком. Этот опыт показывает конфликт конкурентного обновления, который возможен также на REPEATABLE READ.'),
    listing('Листинг 5 — Конфликт SERIALIZABLE и SQLSTATE 40001',protocol('05_serializable.txt')),
    h2('Активность сессий и блокировки'),
    p('В сессии A оставлен незавершённый UPDATE студента id = 3. pg_stat_activity показывает idle in transaction и ожидание ClientRead. В pg_locks видны RowExclusiveLock на students и индекс students_pkey. После UPDATE той же строки в сессии B её ожидание меняется на Lock / transactionid, а pg_blocking_pids указывает PID блокирующей сессии A.'),
    listing('Листинг 6 — Наблюдение pg_stat_activity и pg_locks',protocol('06_locks.txt')),
    p('RowExclusiveLock является блокировкой отношения и совместим с другими RowExclusiveLock. Ожидание второго писателя связано с изменяемой строкой и транзакцией её владельца. В опыте ShareLock на transactionid имеет granted = f. После ROLLBACK сессии A UPDATE сессии B завершается, затем также выполняется ROLLBACK.'),
    h2('Версии строк и VACUUM'),
    listing('Листинг 7 — Системные столбцы и очистка версий',protocol('07_versions.txt')),
    p('У видимых строк xmin указывает транзакцию, создавшую текущую версию. Для id = 1 и id = 2 xmax равен 0. У id = 3 xmax равен 928 при видимом статусе active. Это след отменённого изменения в опыте с блокировками. Ненулевой xmax сам по себе не доказывает удаление строки. VACUUM освобождает место от версий, которые больше не нужны снимкам, а ANALYZE обновляет статистику планировщика.'),
    h2('Буферный кэш и фоновая запись'),
    p('Расширение pg_buffercache установлено через CREATE EXTENSION. После последовательного чтения grade_sheets посчитаны буферы основного файла каждой таблицы. Запрос учитывает базу, табличное пространство, relfilenode и relforknumber = 0.'),
    listing('Листинг 8 — Страницы таблиц в shared_buffers',protocol('08_cache.txt')),
    p('В момент измерения в кэше находятся 128 страниц grade_sheets и одна страница students. Все они отмечены грязными, то есть содержат изменения, требующие записи. pg_stat_bgwriter показывает buffers_clean = 0, maxwritten_clean = 0 и buffers_alloc = 3155. При небольшой нагрузке bgwriter мог не записывать страницы. Эти значения отражают конкретный момент запуска.'),
    h2('WAL и контрольная точка'),
    p('SHOW data_directory возвращает /var/lib/postgresql/data. Журнал расположен в pg_wal, в каталоге найден сегмент размером 16 МБ. Записи WAL описывают изменения до их сохранения в файлах данных. После сбоя PostgreSQL повторяет необходимые изменения из журнала, начиная с точки REDO последней подходящей контрольной точки.'),
    listing('Листинг 9 — WAL и CHECKPOINT до и после нагрузки',protocol('09_wal.txt')),
    table('Таблица 2 — Изменение счётчиков после UPDATE и CHECKPOINT', ['Показатель','До','После','Разность'],[
        ['bgwriter.buffers_clean','0','0','0'],['bgwriter.maxwritten_clean','0','0','0'],
        ['bgwriter.buffers_alloc','3157','3341','184'],
        ['checkpointer.num_requested','1','2','1'],['checkpointer.buffers_written','931','1559','628'],
        ['wal.wal_records','71543','131836','60293'],['wal.wal_bytes','14180823','18721483','4540660']]),
    p('В PostgreSQL 17 статистика контрольных точек выделена в pg_stat_checkpointer. CHECKPOINT увеличил num_requested и вызвал запись грязных буферов. Счётчики bgwriter.buffers_clean и maxwritten_clean сохранили нулевые значения. Изменения WAL в таблице относятся ко всему интервалу измерения, включающему UPDATE 20 000 строк и CHECKPOINT. Перед чтением статистики сбрасывался локальный снимок через pg_stat_clear_snapshot.'),
    h2('Журнал MongoDB и уровни подтверждения'),
    p('В mongosh выполнены db.serverStatus(), getDefaultRWConcern и операции над students. Вывод serverStatus сокращён до storageEngine и счётчиков wiredTiger.log. Полный результат serverStatus сохранён отдельно в logs/12_server_status.json.'),
    listing('Листинг 10 — WiredTiger и проверка concern',protocol('10_mongo.txt')),
    listing('Листинг 11 — Файлы журнала MongoDB',protocol('11_journal.txt')),
    p('В WiredTiger журнал включён. Счётчики показывают 124544 записанных байта журнала, 402 операции записи и 82 операции синхронизации. Эти накопительные значения включают служебную активность сервера. Для записи явно заданы w = majority, j = true и wtimeout = 5000 мс. Получены acknowledged = true, matchedCount = 1 и modifiedCount = 1. Чтение с readConcern majority возвращает документ со статусом academic_leave. Неявные настройки стенда — writeConcern majority и readConcern local.'),
    table('Таблица 3 — Сравнение механизмов СУБД', ['Механизм','PostgreSQL 17','MongoDB 8 с WiredTiger'],[
        ['Видимость данных','MVCC, снимок оператора в RC и транзакции в RR','readConcern управляет гарантиями чтения, snapshot задаёт согласованный снимок в поддерживаемых операциях'],
        ['Конкурентная запись','Блокировки строк, ожидание писателя. В опыте SERIALIZABLE — 40001','Операция над одним документом атомарна. Конфликты обрабатываются движком и механизмами повторения'],
        ['Наблюдение','pg_stat_activity, pg_locks, pg_blocking_pids','serverStatus, currentOp, сведения о транзакциях'],
        ['Кэш','shared_buffers, страницы видны через pg_buffercache','Кэш WiredTiger, метрики wiredTiger.cache в serverStatus'],
        ['Фоновая запись','bgwriter и отдельный checkpointer','Eviction и контрольные точки WiredTiger'],
        ['Журнал и восстановление','pg_wal, правило write-ahead, REDO после контрольной точки','journal/WiredTigerLog, восстановление после контрольной точки'],
        ['Подтверждение записи','COMMIT и настройки synchronous_commit','writeConcern задаёт w, j и время ожидания. majority относится к узлам, j — к журналу']]),
    h1('Заключение'),
    p('Для варианта 5 создан воспроизводимый стенд PostgreSQL и MongoDB с базой botoev_5. Подключения выполнены через консольные и графические клиенты. Опыты подтвердили различие снимков READ COMMITTED и REPEATABLE READ, а конфликт SERIALIZABLE завершился ошибкой 40001. Наблюдение системных представлений позволило связать ожидание писателя с блокирующей транзакцией. Измерены страницы кэша, рост WAL и результат CHECKPOINT. В MongoDB проверены WiredTiger, журналирование и операции с majority и j = true.'),
    h1('Ответы на контрольные вопросы'),
]

qa = [
('В чем отличие модели MVCC от блокировочного подхода к управлению параллельным доступом?', 'MVCC хранит несколько версий данных. Читатель выбирает видимую версию по снимку, поэтому обычное чтение может продолжаться при обновлении строки другим процессом. В подходе с блокировками чтения и записи чаще требуют взаимного ожидания. В PostgreSQL MVCC сочетается с блокировками для согласования писателей и изменений структуры.'),
('Что такое версия строки в PostgreSQL и какие системные столбцы ее описывают?', 'Версия — отдельное физическое состояние логической строки. UPDATE создаёт новую версию и помечает прежнюю. xmin и xmax содержат сведения о транзакциях создания и удаления либо изменения, cmin и cmax — номера команд внутри транзакции, ctid — физический адрес версии. ctid может изменяться при обновлении.'),
('Чем READ COMMITTED отличается от REPEATABLE READ с точки зрения видимости данных внутри транзакции?', 'В READ COMMITTED каждый оператор получает новый снимок. REPEATABLE READ сохраняет снимок, полученный первым оператором обращения к данным, до конца транзакции. Поэтому чужой COMMIT виден следующему SELECT в RC, а повторный SELECT в RR продолжает видеть прежнее значение. Это подтверждено листингами 3 и 4.'),
('Что такое аномалия serialization failure и когда она возникает на уровне SERIALIZABLE?', 'Ошибка serialization failure возникает, когда СУБД прерывает транзакцию для сохранения гарантий изоляции. Аномалия сериализации означала бы результат, несовместимый с последовательным выполнением транзакций. PostgreSQL SERIALIZABLE отслеживает опасные зависимости и отклоняет одну из транзакций. В листинге 5 зафиксирован частный случай конкурентного изменения одной строки.'),
('Какая ошибка и код SQLSTATE возвращаются PostgreSQL при конфликте сериализации?', 'В выполненном опыте получены ERROR: 40001: could not serialize access due to concurrent update и SQLSTATE=40001. После такой ошибки выполняется ROLLBACK, затем при необходимости повторяется вся транзакция. Команды обеих сессий приведены в листинге 5.'),
('Для чего нужна процедура VACUUM и как она связана с MVCC?', 'Старые версии после UPDATE и DELETE занимают место, пока могут быть нужны снимкам. VACUUM освобождает это место для повторного использования после завершения соответствующих транзакций, обслуживает карту видимости и предотвращает проблемы переполнения идентификаторов транзакций. Для обновления статистики используется ANALYZE, в том числе VACUUM (ANALYZE).'),
('Что показывают xmin и xmax в SELECT xmin, xmax, * FROM таблица?', 'xmin — идентификатор транзакции, создавшей версию. xmax равен нулю для версии без пометки удаления либо содержит данные об удалении или блокировке. Для интерпретации нужны статус транзакции и флаги кортежа. В листинге 7 строка id = 3 видна с xmax = 928 после отката изменения. У id = 1 и id = 2 xmax = 0.'),
('Что такое буферный кэш и зачем он нужен?', 'Буферный кэш PostgreSQL — область shared_buffers, в которой размещаются страницы таблиц и индексов. Повторное обращение к странице может обслуживаться из памяти, уменьшая дисковый ввод-вывод. Изменённые страницы становятся грязными и позднее записываются на диск с соблюдением правила WAL.'),
('Какую информацию можно получить из pg_buffercache?', 'Представление описывает отдельные буферы, включая базу, табличное пространство, файл отношения, номер страницы, признак isdirty и счётчик использования. В листинге 8 для основного файла grade_sheets найдено 128 страниц, для students — одна. Фильтры по базе и пространству исключают совпадения relfilenode разных объектов.'),
('Что показывает pg_stat_bgwriter и какова роль bgwriter?', 'pg_stat_bgwriter в PostgreSQL 17 содержит buffers_clean, maxwritten_clean, buffers_alloc и время сброса. bgwriter заранее записывает часть грязных страниц, облегчая выделение буферов рабочим процессам. Статистика checkpointer находится отдельно. В опыте buffers_clean = 0, а buffers_alloc вырос с 3157 до 3341 за интервал нагрузки.'),
('Что такое WAL и зачем сначала писать изменения в журнал?', 'WAL обеспечивает восстановление. Описание изменения должно оказаться в устойчивом журнале до записи соответствующей страницы данных. Это позволяет подтверждать транзакции без немедленной записи всех изменённых страниц и восстанавливать их посредством REDO. Последовательная запись журнала также уменьшает стоимость ввода-вывода.'),
('Что происходит при выполнении CHECKPOINT?', 'Сервер записывает страницы, необходимые для контрольной точки, синхронизирует файлы и фиксирует информацию о контрольной точке в WAL. Это ограничивает объём последующего восстановления. В листинге 9 num_requested увеличился с 1 до 2, buffers_written — с 931 до 1559.'),
('Как WAL используется при восстановлении после сбоя?', 'Сервер находит последнюю подходящую контрольную точку и начинает чтение WAL с указанной точки REDO. Он повторяет необходимые изменения страниц. Видимость восстановленных версий определяется состоянием транзакций, поэтому незавершённые транзакции не становятся подтверждёнными. Для восстановления на момент времени дополнительно нужны физическая резервная копия и архив WAL.'),
('Чем уровни SQL отличаются от реализации PostgreSQL и какие аномалии возможны?', 'В PostgreSQL READ UNCOMMITTED действует как READ COMMITTED. Грязное чтение исключено на всех уровнях. В RC возможны неповторяемые и фантомные чтения и аномалии сериализации. В RR исключены неповторяемые и фантомные чтения, но возможна аномалия сериализации. SERIALIZABLE исключает её для успешно завершённых транзакций, используя откаты с ошибкой 40001.'),
('Что показывает pg_stat_activity и как определить долгую или зависшую транзакцию?', 'Представление содержит PID, базу, пользователя, application_name, состояние, времена xact_start и query_start, ожидание и текст запроса. Большой возраст транзакции и idle in transaction требуют проверки клиента. Активная сессия с wait_event_type = Lock может ждать другую транзакцию. В листинге 6 блокирующая сессия сначала находится в idle in transaction.'),
('Чем блокировка строки отличается от блокировки таблицы и что видно в pg_locks?', 'Строковая блокировка согласует изменение конкретного кортежа, а блокировка отношения защищает объект таблицы в заданном режиме. RowExclusiveLock в pg_locks является табличной и сама по себе допускает другие UPDATE. В листинге 6 ожидающий писатель имеет ShareLock на transactionid с granted = f и tuple / ExclusiveLock. Большинство сведений о владельцах строковых блокировок хранится в самих кортежах.'),
('Как MongoDB обеспечивает атомарность одного документа и как это связано с MVCC PostgreSQL?', 'Одна операция изменения документа атомарна, в том числе при изменении нескольких его полей и элементов вложенного массива. PostgreSQL MVCC определяет видимость версий строк в транзакциях. WiredTiger также использует версионность и оптимистическое управление конкуренцией. Для согласованного изменения нескольких документов MongoDB предоставляет отдельные транзакции, доступные в replica set и sharded cluster.'),
('Что такое writeConcern и readConcern в MongoDB?', 'writeConcern определяет подтверждение записи. w задаёт число узлов или majority, j = true требует записи в журнал, wtimeout ограничивает ожидание подтверждений. readConcern определяет гарантии чтения. local допускает данные без подтверждения большинством, majority возвращает подтверждённые большинством данные, snapshot задаёт согласованный снимок в поддерживаемых операциях. В опыте явно проверены majority и j = true.')
]
for i, (question, answer) in enumerate(qa,1):
    blocks.extend([p(f'{i}. {question}',bold=True),p(answer)])

sources = [
    ('PostgreSQL 17. Transaction Isolation','https://www.postgresql.org/docs/17/transaction-iso.html'),
    ('PostgreSQL 17. The Cumulative Statistics System','https://www.postgresql.org/docs/17/monitoring-stats.html'),
    ('PostgreSQL 17. Explicit Locking','https://www.postgresql.org/docs/17/explicit-locking.html'),
    ('PostgreSQL 17. System Columns','https://www.postgresql.org/docs/17/ddl-system-columns.html'),
    ('PostgreSQL 17. pg_buffercache','https://www.postgresql.org/docs/17/pgbuffercache.html'),
    ('PostgreSQL 17. Write Ahead Logging','https://www.postgresql.org/docs/17/wal-intro.html'),
    ('PostgreSQL 17. Routine Vacuuming','https://www.postgresql.org/docs/17/routine-vacuuming.html'),
    ('MongoDB. Journaling','https://www.mongodb.com/docs/manual/core/journaling/'),
    ('MongoDB. Write Concern','https://www.mongodb.com/docs/manual/reference/write-concern/'),
    ('MongoDB. Read Concern','https://www.mongodb.com/docs/manual/reference/read-concern/'),
    ('Whynot830. Генератор отчётов report-gen','https://github.com/Whynot830/report-gen')]
blocks.extend([h1('Список использованных источников'),refs(*[
    f'{name}. {url} (дата обращения 28.11.2026).' for name,url in sources])])

meta = dict(work_no=1,student_label='Студент группы ИКМО-06-25',student_name='Ботоев В. П.',
            discipline='Системы управления реляционными и нереляционными базами данных',
            template='template/reference.docx',output='report/ИКМО-06-25_БотоевВП_ПР1.docx')
path = build_report({'meta':meta,'blocks':blocks},base=ROOT)
doc = Document(path)
# В исходном генераторе поле группы объединено с ФИО в правой ячейке.
for t in doc.tables[:2]:
    for row in t.rows:
        if row.cells and 'Студент' in row.cells[0].text:
            row.cells[0].paragraphs[0].text = 'Студент группы'
            row.cells[1].paragraphs[0].text = 'ИКМО-06-25 Ботоев В. П.'
for para in doc.paragraphs:
    if para.text == 'Сгенерировать содержание':
        para.clear()
        fld = OxmlElement('w:fldSimple')
        fld.set(qn('w:instr'),'TOC \\o "1-2" \\h \\z \\u')
        para._p.append(fld)
    if para.style.name.startswith('Heading 1'):
        para.paragraph_format.page_break_before = True
    if para.style.name == 'Code':
        para.paragraph_format.keep_together = False
        para.paragraph_format.keep_with_next = False
        for run in para.runs:
            run.font.name='Consolas'
            run.font.size=Pt(9)
    if para.text.startswith(('Листинг ','Таблица ')):
        para.paragraph_format.keep_with_next=True
    if any(para.text.startswith(f'{i}. ') for i in range(1,19)) and any(r.bold for r in para.runs):
        para.paragraph_format.keep_with_next=True
    if para.style.name == 'References List':
        para.paragraph_format.alignment=0
        para.paragraph_format.line_spacing=1.0
        para.paragraph_format.space_after=Pt(6)
        for run in para.runs:
            run.font.size=Pt(12)
    if para.text.startswith('Рисунок '):
        para.paragraph_format.keep_with_next=False
    if para._p.findall('.//' + qn('w:drawing')):
        para.paragraph_format.keep_with_next=True
for t in doc.tables[2:]:
    header = OxmlElement('w:tblHeader')
    t.rows[0]._tr.get_or_add_trPr().append(header)
    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
doc.core_properties.author='Ботоев В. П.'
doc.core_properties.last_modified_by='Ботоев В. П.'
doc.core_properties.title='Практическая работа 1 Инструментарий и архитектура СУБД'
doc.save(path)
print(path)
