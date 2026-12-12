from pathlib import Path
import sys
import textwrap
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from reportgen.generator import build_report,h1,h2,p,fig,table,listing,refs

blocks=[]
def add(*items): blocks.extend(items)
def read(path): return (ROOT/path).read_text(encoding='utf-8-sig')
def code(number,title,text):
    lines=[]
    for line in text.splitlines():
        if line.strip(): lines.extend(textwrap.wrap(line,width=93,replace_whitespace=False,drop_whitespace=False) or [' '])
    for start in range(0,len(lines),52):
        caption=f'Листинг {number} — {title}' if start==0 else f'Продолжение листинга {number}'
        add(listing(caption,'\n'.join(lines[start:start+52])))

add(h1('Цель работы и задачи'),p('Цель работы — спроектировать и реализовать логическую и физическую структуру базы данных деканата в PostgreSQL и документную модель в MongoDB, настроить чтение данных из клиентского приложения.'),p('Вариант 5 «Университет (деканат)». Требуется построить ER-диаграмму, создать отдельную схему botoev_5, задать ограничения, обосновать типы данных, настроить табличное пространство и FILLFACTOR, подготовить документную модель с тестовыми данными и проверить обработку ошибок подключения.'))
add(h1('Ход работы'),h2('Логическая модель'),p('Спроектированы девять сущностей. Кафедра объединяет группы и преподавателей. Группа включает студентов. Студенту может соответствовать один студенческий билет, связь обеспечивается общим первичным ключом student_cards.student_id, который одновременно является внешним ключом. Обязательность наличия билета у каждого студента моделью не задаётся. Связь M:M между группами и дисциплинами раскрыта через curriculum. Ведомость связывает студента, дисциплину и преподавателя, расписание — группу, дисциплину и преподавателя.'),fig('diagrams/university.png','ER-диаграмма базы деканата [Разработано автором]',width_cm=16.5),p('В диаграмме PK обозначает первичный ключ, FK — внешний ключ, UQ — уникальное ограничение. Связь 1:0..1 является необязательной связью один к одному. Пара group_id и discipline_id образует составной первичный ключ curriculum. Нормализация отделяет справочники от фактов обучения и исключает повторное хранение названия кафедры в каждой строке студента.'))
add(h2('Развёртывание и физическая схема'),p('Подготовлен отдельный Docker Compose проект pr2_botoev_5 с PostgreSQL 17 и MongoDB 8. PostgreSQL опубликован на 127.0.0.1:55436, MongoDB — на 127.0.0.1:27026. Для файлов кластера, табличного пространства и MongoDB используются три именованных тома.'))
code(1,'Контейнеры и порты',read('logs/00_start.txt'))
code(2,'Подготовка табличного пространства',"docker compose exec -T postgres sh -c\n'mkdir -p /mnt/storage/university_ts &&\n chown postgres:postgres /mnt/storage/university_ts &&\n chmod 700 /mnt/storage/university_ts'\nCREATE TABLESPACE university_ts\nLOCATION '/mnt/storage/university_ts';\nCREATE TABLESPACE")
add(p('CREATE TABLESPACE выполнена вне блока транзакции. Каталог /mnt/storage/university_ts принадлежит postgres и размещён на томе pg_tablespace. Отдельный том обеспечивает сохранение файлов при пересоздании контейнера. Физически он использует хранилище Docker Desktop, что позволяет воспроизвести размещение без дополнительного диска. SET default_tablespace = university_ts действует при создании таблиц и их индексов.'))
code(3,'Полная схема PostgreSQL',read('sql/01_schema.sql'))
add(table('Таблица 1 — Типы данных столбцов и причины выбора',['Столбцы','Тип и обоснование'],[
['departments.id, department_id','SMALLINT для небольшого справочника кафедр и его внешних ключей'],
['id в student_groups, teachers, disciplines, students и ссылки на них; student_cards.student_id','INTEGER — компактный целочисленный ключ с достаточным диапазоном'],
['grade_sheets.id, timetable.id','BIGINT для накапливаемых записей ведомостей и расписания'],
['departments.code, disciplines.code','VARCHAR(12) для ограниченного кода'],
['student_groups.name, card_number, room','VARCHAR(20) для коротких идентификаторов'],
['students.email','VARCHAR(254), UNIQUE и CHECK формата адреса'],
['name кафедры и дисциплины, full_name студента и преподавателя','TEXT для названий переменной длины'],
['students.status','TEXT с CHECK допустимых состояний и DEFAULT active'],
['disciplines.credits','NUMERIC(4,1) точно хранит дробные зачётные единицы'],
['curriculum.semester, grade_sheets.grade','SMALLINT, CHECK ограничивает семестр 1–12 и оценку 2–5'],
['issued_on, expires_on, assessed_on','DATE для календарных дат, CHECK проверяет срок билета'],
['status_changed_at, starts_at','TIMESTAMPTZ для событий с определённым моментом времени']]))
add(h2('Размещение и ограничения целостности'),p('В university_ts размещены все 9 таблиц и 17 индексов, всего 26 отношений. Для students выбран FILLFACTOR 70. Резерв 30 процентов страницы предназначен для новых версий строк при изменении status и status_changed_at. При наличии свободного места и неизменности индексированных столбцов возможны HOT-обновления. Выбор является проектным решением, сравнительный замер производительности в этой работе не выполнялся.'),fig('screenshots/tablespace.jpg','Девять таблиц в university_ts и FILLFACTOR 70'),p('Подготовлено по три записи в каждой основной таблице и пять строк учебного плана. Проверены чтение объединённых данных и нарушения UNIQUE, FOREIGN KEY и CHECK. Попытка добавить второй билет тому же студенту отклонена первичным ключом student_cards. Ошибочные операции выполнены в отдельных транзакциях и отменены.'))
code(4,'Количество тестовых записей',read('logs/02_data.txt'))
verify=read('logs/04_verify.txt')
code(5,'Проверка физического размещения и ограничений',verify)
add(fig('screenshots/students.jpg','Чтение студентов групп и студенческих билетов'))
add(h2('Документная модель MongoDB'),p('Созданы семь коллекций. Карточка студента встраивается в students как объект card, поскольку читается вместе со студентом и имеет ограниченный размер. Учебный план встраивается массивом curriculum в документ groups. Оценки одной ведомости встраиваются в массив entries. Для большой ведомости потребуется контролировать размер документа и при необходимости вынести оценки в отдельную коллекцию.'),p('Справочники departments, teachers и disciplines хранятся отдельно. Поля department_id, group_id, discipline_id, teacher_id и entries.student_id задают ссылки. MongoDB не проверяет их как FOREIGN KEY, поэтому согласованность ссылок обеспечивает приложение. Расписание и ведомости выделены в отдельные коллекции, поскольку количество событий растёт независимо от справочников.'),table('Таблица 2 — Коллекции документной модели',['Коллекция','Содержимое','Документов'],[['departments','Код и название кафедры','3'],['groups','Кафедра и встроенный учебный план','3'],['teachers','Преподаватель и ссылка на кафедру','3'],['disciplines','Код название и точные зачётные единицы Decimal128','3'],['students','Студент ссылка на группу и встроенный билет','3'],['grade_sheets','Дисциплина преподаватель дата и массив оценок','3'],['timetable','Группа дисциплина преподаватель время и аудитория','3']]),p('Для коллекций задан базовый JSON Schema валидатор целочисленного _id. Дополнительно создан уникальный индекс students.email. Это минимальные проверки структуры, остальные доменные правила заданы проектом и проверяются приложением. В скрипте использованы replaceOne с upsert, поэтому повторный запуск восстанавливает те же тестовые документы.'))
code(6,'Результат заполнения MongoDB и проверки целостности',read('logs/03_mongo.txt'))
add(p('В каждой коллекции ровно три документа, что удовлетворяет требованию 3–5 записей. Ошибка 11000 подтверждает отклонение повторного email, ошибка 121 — отклонение строкового _id валидатором. Полный исполняемый код модели сохранён в mongo/03_model.js.'))
add(h2('Клиентское приложение'),p('Клиент client/read_university.py написан на Python и использует psycopg 3 для PostgreSQL и PyMongo для MongoDB. В PostgreSQL читается соединение students и student_groups, в MongoDB — проекция документов students. DSN и URI берутся из переменных PG_DSN и MONGO_URI, локальные значения заданы по умолчанию.'))
code(7,'Клиент чтения с обработкой исключений',read('client/read_university.py'))
code(8,'Успешное чтение обеих СУБД',read('logs/05_client_ok.txt'))
add(p('Для отрицательной проверки обе строки подключения направлены на недоступный порт 1. PostgreSQL сообщил ConnectionTimeout, MongoDB — ServerSelectionTimeoutError. Ошибка первой СУБД не прерывает проверку второй, итоговый код завершения равен 1. В штатном запуске код равен 0. Соединение PostgreSQL закрывает контекстный менеджер, MongoClient закрывается в finally.'))
code(9,'Обработка недоступных серверов',read('logs/06_client_error.txt'))
add(h1('Заключение'),p('Для варианта 5 спроектированы реляционная и документная модели деканата. Реализованы девять таблиц со связями 1:M, M:M и необязательной 1:1, ключами и ограничениями доменов. Все 26 отношений размещены в university_ts, для students установлен FILLFACTOR 70. В MongoDB созданы семь коллекций по три документа, выполнены проверки валидатора и уникального индекса. Клиент прочитал обе базы и корректно обработал недоступность серверов.'))
add(h1('Ответы на контрольные вопросы'))
qa=[
('В чем разница между логической и физической моделью данных?','Логическая модель задаёт сущности и связи деканата. Физическая определяет конкретные таблицы, типы столбцов, индексы, схему botoev_5, university_ts и FILLFACTOR.'),
('Какие типы связей присутствуют в ER-диаграмме?','1:M — кафедра и группы, группа и студенты. M:M — группы и дисциплины через curriculum. 1:0..1 — студент и студенческий билет. Общий PK/FK запрещает второй билет для одного студента.'),
('Как реализуется связь многие ко многим?','Таблица curriculum содержит group_id и discipline_id как внешние ключи. Вместе они образуют первичный ключ, предотвращающий повтор одной пары.'),
('Зачем нужна нормализация базы данных?','Она уменьшает дублирование и предотвращает аномалии вставки, удаления и обновления. Название кафедры хранится в departments, а студенты связаны с ней через группу.'),
('Что такое схема в PostgreSQL?','Схема является пространством имён внутри базы. В botoev_5 находятся объекты второй работы. Квалифицированное имя botoev_5.students однозначно выбирает таблицу независимо от search_path.'),
('Чем SERIAL и IDENTITY отличаются от ручного ключа?','Они используют последовательность для конкурентного назначения числового значения. GENERATED ALWAYS AS IDENTITY запрещает обычную ручную подстановку без специального переопределения. Уникальность обеспечивается PRIMARY KEY. Пропуски после откатов допустимы.'),
('Какие ограничения использованы и зачем?','PRIMARY KEY идентифицирует строку, FOREIGN KEY проверяет существование связанного объекта, NOT NULL требует значение, UNIQUE запрещает повтор email или номера билета. CHECK ограничивает статус, оценку, семестр и даты. DEFAULT задаёт active, now() и текущую дату.'),
('Что такое табличное пространство?','Это именованное расположение файлов отношений кластера. Его используют для распределения данных по хранилищам. В работе university_ts расположен на отдельном постоянном Docker-томе /mnt/storage.'),
('Что означает FILLFACTOR?','Параметр задаёт целевую заполненность страниц при их заполнении. Значение 70 оставляет место для версий при UPDATE. Оно может увеличить вероятность HOT и уменьшить обновления индексов, ценой большего исходного размера таблицы.'),
('Почему важен выбор типа данных?','Тип определяет допустимые значения, точность, размер хранения и сравнение. NUMERIC точно хранит зачётные единицы, DATE исключает лишнее время, TIMESTAMPTZ сохраняет момент события, SMALLINT подходит ограниченным числам.'),
('Чем отличается документная модель от реляционной?','Реляционная модель представляет данные таблицами с внешними ключами и соединениями. MongoDB хранит BSON-документы, допускает вложенные объекты и массивы. В работе билет и учебный план встроены, а общие справочники связаны идентификаторами.'),
('Когда встраивать данные и когда использовать ссылки?','Встраивание подходит совместно читаемым данным ограниченного размера, например одному билету студента. Ссылки подходят общим справочникам и независимо растущим событиям, например дисциплинам и расписанию.'),
('Как гибкая схема влияет на контроль целостности?','Приложение должно согласовать структуру и обязательные поля. JSON Schema и индексы позволяют проверять часть правил на сервере. В работе валидатор отклоняет строковый _id, индекс предотвращает повтор email, ссылки требуют отдельной проверки.'),
('Какие драйверы использует клиент?','psycopg 3 с бинарной реализацией libpq для PostgreSQL и pymongo 4 для MongoDB. Зависимости перечислены в requirements.txt, версии установленного запуска записаны в logs/versions.txt.'),
('Как обрабатывается ошибка подключения?','Фрагменты except psycopg.Error as exc и except PyMongoError as exc в листинге 7 перехватывают ошибки драйверов. Устанавливается failed = True, после проверки обеих СУБД возвращается код 1. Тайм-ауты ограничивают ожидание.'),
('Что произойдёт без закрытия соединений?','Накопятся серверные подключения, сокеты и ресурсы. Можно исчерпать лимит соединений и удерживать транзакции. В клиенте PostgreSQL закрывается контекстным менеджером, MongoClient — в finally.'),
('Сколько операторов нужно для создания одной сущности?','Для students в PostgreSQL выполнен один CREATE TABLE с ограничениями и отдельный INSERT для трёх строк. Для MongoDB выполнены createCollection с валидатором, createIndex и по одному replaceOne с upsert на документ, всего пять операций для трёх студентов. Без явной валидации первая запись могла бы создать коллекцию автоматически. Число команд зависит от выбранных гарантий целостности.')]
for i,(q,a) in enumerate(qa,1):add(p(f'{i}. {q}',bold=True),p(a))
add(h1('Список использованных источников'),refs('PostgreSQL 17. CREATE TABLE. https://www.postgresql.org/docs/17/sql-createtable.html','PostgreSQL 17. Tablespaces. https://www.postgresql.org/docs/17/manage-ag-tablespaces.html','MongoDB. Data Modeling. https://www.mongodb.com/docs/manual/data-modeling/','Psycopg 3. Basic usage. https://www.psycopg.org/psycopg3/docs/basic/usage.html','MongoDB. PyMongo. https://www.mongodb.com/docs/languages/python/pymongo-driver/current/','Whynot830. report-gen. https://github.com/Whynot830/report-gen'))
meta=dict(work_no=2,student_label='Студент группы ИКМО-06-25',student_name='Ботоев В. П.',discipline='Системы управления реляционными и нереляционными базами данных',template='template/reference.docx',output='report/ИКМО-06-25_БотоевВП_ПР2.docx')
path=build_report({'meta':meta,'blocks':blocks},base=ROOT)
d=Document(path)
for t in d.tables[:2]:
 for row in t.rows:
  if 'Студент' in row.cells[0].text:
   row.cells[0].paragraphs[0].text='Студент группы'
   row.cells[1].paragraphs[0].text='ИКМО-06-25 Ботоев В. П.'
for para in d.paragraphs:
 if para.text=='Сгенерировать содержание':
  para.clear();f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'TOC \\o "1-2" \\h \\z \\u');para._p.append(f)
 if para.style.name=='Heading 1':para.paragraph_format.page_break_before=True
 if para.text.startswith('Продолжение листинга'):
  para.paragraph_format.page_break_before=True
 if para.text.startswith(('Листинг ','Продолжение листинга','Таблица ')) or any(r.bold for r in para.runs):
  para.paragraph_format.keep_with_next=True
 if para.style.name=='Code':
  para.paragraph_format.keep_together=True
  para.paragraph_format.keep_with_next=False
  for r in para.runs:r.font.name='Consolas';r.font.size=Pt(9)
 if para._p.findall('.//'+qn('w:drawing')):para.paragraph_format.keep_with_next=True
 if para.style.name=='References List':
  para.paragraph_format.alignment=0;para.paragraph_format.line_spacing=1
  for r in para.runs:r.font.size=Pt(12)
for t in d.tables[2:]:
 t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
 for row in t.rows:row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
d.core_properties.author='Ботоев В. П.'
d.core_properties.last_modified_by='Ботоев В. П.'
d.save(path)
print(path)
