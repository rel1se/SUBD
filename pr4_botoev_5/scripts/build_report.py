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
    for start in range(0,len(lines),40):
        caption=f'Листинг {number} — {title}' if start==0 else f'Продолжение листинга {number}'
        add(listing(caption,'\n'.join(lines[start:start+40])))



add(h1('Цель работы и задачи'),p('Цель работы — научиться выполнять запросы внутри функций PL/pgSQL, обрабатывать строки курсорами, строить динамический SQL и работать с массивами в PostgreSQL и MongoDB. Работа выполнена для варианта 5 «Университет (деканат)» на базе botoev_5.'),p('В работе выполнены шесть заданий: получение строки через SELECT INTO и вызов через PERFORM; явный курсор; курсор с параметром; динамический запрос EXECUTE USING; столбец-массив и запросы unnest, array_agg, ANY; массивы MongoDB с $unwind, $push, $addToSet и $elemMatch. Результаты показаны на скриншотах реального запуска, исходный код сохранён в проекте.'))
add(h1('Ход работы'),h2('Подготовка данных'),p('Использован сохранённый стенд PostgreSQL 17 и MongoDB 8 из предыдущих работ. PostgreSQL доступен на 127.0.0.1:55436, MongoDB — на 127.0.0.1:27026. Объекты PostgreSQL находятся в схеме botoev_5. Проект содержит исходную схему и тестовые данные, поэтому его можно запустить и на пустых Docker-томах.'),p('Для обработки курсором добавлена история: по 1000 оценок для трёх студентов. Даты истории начинаются 02.09.2023 и заканчиваются до ноября 2026 года. Вместе с тремя исходными ведомостями таблица grade_sheets содержит 3003 строки. INSERT с ON CONFLICT DO NOTHING позволяет повторить подготовку без дублирования истории.'),fig('screenshots/01_history.png','Проверка количества оценок и диапазона дат',width_cm=16.5))
add(h2('SELECT INTO и PERFORM'),p('Созданы таблица call_log и функции log_call и student_card. Сначала student_card вызывает PERFORM log_call: запись появляется в журнале, а возвращаемый номер мне здесь не нужен. Затем SELECT INTO STRICT получает строку студента по e-mail. Регистр адреса приводится к нижнему через lower().'),p('Карточка возвращает ФИО, группу, количество оценок, среднюю оценку, последнюю дату и признак наличия пятёрки. SELECT INTO записывает результаты запросов в выходные параметры. PERFORM 1 FROM проверяет наличие пятёрки, а FOUND сохраняет результат этой проверки. Функция объявлена VOLATILE, потому что она записывает данные в журнал [1].'),fig('screenshots/02_card.png','Получение карточки студента по адресу BOTOEV@EXAMPLE.ORG',width_cm=16.5),p('У Ботоева найдено 1001 оценивание, средняя оценка за всю историю — 2,50, последняя дата — 28.11.2026. Пятёрка есть, поэтому has_excellent = true. Для отсутствующего адреса получена ожидаемая ошибка NO_DATA_FOUND с кодом P0002. В проверке сравнивается число записей call_log до и после ошибки: неудачная запись отменяется вместе с ошибочным вызовом. Исходники — sql/02_card.sql, проверка — sql/06_verify.sql.'))
add(h2('Отчёт с явным курсором'),p('Функция student_grade_report обрабатывает строки grade_sheets по одной. Курсор объявлен в DECLARE и сортирует записи по студенту, дате и номеру ведомости. OPEN открывает выборку, FETCH переносит очередную строку в RECORD. Пока FOUND = true, цикл считает оценки и сумму баллов одного студента. При переходе к следующему студенту RETURN NEXT выдаёт готовую строку, в конце выполняется CLOSE [2].'),fig('screenshots/03_cursor.png','Агрегированный результат обработки 3003 строк явным курсором',width_cm=16.5),p('Для каждого студента обработано 1001 оценивание. У Ботоева сумма баллов 2505 и средняя 2,50; у Иванова — 3004 и 3,00; у Петрова — 3503 и 3,50. Суммарно обработано 3003 строки. Результат сравнен с обычным запросом GROUP BY через EXCEPT ALL в обе стороны: число различий равно 0. Это проверка правильности расчёта; преимущество курсора по скорости не измерялось. Код функции находится в sql/03_cursors.sql.'))
add(h2('Курсор с параметром и цикл FOR'),p('В group_grade_report курсор cur_students принимает параметр c_group и выбирает студентов нужной группы. Цикл FOR r IN cur_students(p_group) LOOP сам выполняет открытие, чтение строк и закрытие курсора. Для каждого студента SELECT INTO получает число и среднюю оценку за заданный период. Начало периода включается, конец не включается.'),fig('screenshots/04_parameter.png','Параметризованный курсор для ноября и пустого октября',width_cm=16.5),p('Для группы ИКМО-06-25 в ноябре найдено одно оценивание Ботоева со средней 5,00. За октябрь оценок нет: функция вернула количество 0 и среднюю 0. Эти результаты отличаются от средней за всю историю в предыдущем пункте, потому что здесь задан период. Если начало не раньше конца, функция выдаёт ошибку 22023.'))
add(h2('Динамический SQL'),p('Функция search_students принимает имя столбца фильтра, искомое значение и столбец сортировки. Список допустимых имён ограничен id, full_name, email, status и group_id. Строка запроса строится через format с %I для имён столбцов. Значение передаётся отдельно через EXECUTE ... USING p_value и подставляется в $1. quote_literal используется только для понятного диагностического сообщения, а не для включения значения в SQL [1].'),fig('screenshots/05_dynamic.png','Поиск студента по динамически выбранному столбцу group_id',width_cm=16.5),p('Обычный вызов search_students(\'group_id\', \'1\') нашёл Ботоева. Затем вместо e-mail передана строка с фрагментом SQL: апостроф, OR true и комментарий. Она обрабатывается как обычное значение и не меняет условие запроса.'),fig('screenshots/06_injection.png','Проверка динамического запроса с опасной строкой в значении',width_cm=16.5),p('Число найденных строк равно 0. Попытка передать email OR true -- как имя столбца также проверена: она отклонена с кодом 22023. Разрешённые имена проверяются отдельно от значений. Полный код — sql/04_dynamic.sql.'))
add(h2('Массивы PostgreSQL'),p('В students добавлен столбец skills типа text[] с пустым массивом по умолчанию. CHECK разрешает навыки SQL, Python и MongoDB. У Ботоева заданы SQL и Python, у Иванова — SQL и MongoDB, у Петрова — Python и MongoDB. Для массива создан GIN-индекс; проверка его производительности в работу не входит.'),fig('screenshots/07_arrays.png','Проверка ANY и включения нескольких навыков через @>',width_cm=16.5),p('Условие \'SQL\' = ANY(skills) нашло Ботоева и Иванова. Условие skills @> ARRAY[\'SQL\',\'Python\'] выполнилось только для Ботоева. В первом случае ищется одно значение, во втором — наличие всех перечисленных навыков [3].'),fig('screenshots/08_unnest_agg.png','Разворачивание unnest и обратная сборка array_agg',width_cm=16.5),p('unnest разворачивает навыки в отдельные строки, а array_agg собирает ФИО студентов по каждому навыку. MongoDB знают Иванов и Петров, Python — Ботоев и Петров, SQL — Ботоев и Иванов. Порядок элементов результата задан внутри array_agg. Запросы сохранены в sql/05_arrays.sql.'))
add(h2('Массивы MongoDB'),p('В документах students создан аналогичный массив skills. Для сравнения операторов сначала к навыкам Ботоева добавлен SQL через $push. Получился повтор: SQL, Python, SQL. Следующий $addToSet с тем же SQL ничего не добавил, но уже существующий повтор остался [4].'),fig('screenshots/09_mongo_push.png','Сравнение добавления навыка через $push и $addToSet',width_cm=16.5),p('Затем $unwind развернул массив. В $group накопитель $push собрал все значения, включая повтор SQL, а $addToSet собрал уникальные навыки. Порядок элементов уникального набора не гарантируется.'),fig('screenshots/10_mongo_unwind.png','Результат $unwind и сборки массива с повтором и без повторов',width_cm=16.5),p('Для проверки $elemMatch подготовлена ведомость 40004 с двумя элементами entries: студент 1 получил 3, студент 2 получил 5. Обычные условия entries.student_id = 1 и entries.grade = 5 находят документ, хотя выполняются на разных элементах массива. С $elemMatch обе проверки относятся к одному элементу [5].'),fig('screenshots/11_mongo_elemMatch.png','Сравнение условий на разных элементах и оператора $elemMatch',width_cm=16.5),p('Получены результаты: separateConditions = 1, sameElement = 0, correctPair = 1. То есть пятёрки у студента 1 в этой ведомости нет, а тройка есть. После опыта массив навыков Ботоева восстановлен в SQL, Python. Весь сценарий и проверки находятся в mongo/07_arrays.js.'))
add(h1('Заключение'),p('В работе выполнены все шесть заданий. SELECT INTO использован для получения карточки студента, PERFORM — для записи журнала и проверки существования строки. Явный курсор обработал 3003 оценки и дал тот же результат, что GROUP BY. Курсор с параметром сформировал отчёт по группе и периоду. Динамический поиск безопасно передаёт значения через USING и проверяет имена столбцов. В PostgreSQL и MongoDB созданы массивы навыков, проверены их разворачивание, сборка и поиск элементов. Результаты подтверждены скриншотами и автоматическими проверками.'))
add(h1('Ответы на контрольные вопросы'))
qa=[
('1. Чем PERFORM отличается от простого вызова SELECT внутри тела функции PL/pgSQL?','Если результат запроса мне не нужен, я использую PERFORM. Например, я записываю вызов в журнал и не сохраняю номер записи. Если результат нужен, использую SELECT INTO. Обычный SELECT без указания, куда записать результат, внутри такой функции вызовет ошибку.'),
('4. Из каких этапов состоит работа с явным курсором?','Сначала объявляю курсор и его запрос. Потом открываю его через OPEN, получаю строки командой FETCH и обрабатываю их в цикле. Когда строки закончились, закрываю курсор через CLOSE.'),
('13. Что делает функция unnest и для чего она нужна?','unnest превращает массив в отдельные строки. Например, у студента записан список навыков. После unnest каждый навык становится отдельной строкой, и мне проще сгруппировать или посчитать эти данные.'),
('16. Как выглядит эквивалент массива в документе MongoDB и какой оператор разворачивает массив в отдельные документы?','В MongoDB это обычное поле с массивом, например skills: [\'SQL\', \'Python\']. Чтобы получить по одному документу на каждый навык, я использую $unwind.'),
('17. Чем push отличается от addToSet при добавлении элемента в массив документа MongoDB?','$push добавляет значение, даже если такое уже есть. $addToSet добавляет его только тогда, когда такого значения ещё нет. При этом старые повторы он сам не удаляет.')]
for q,a in qa:add(p(q,bold=True),p(a))
add(h1('Список использованных источников'))
source_data=[
('PostgreSQL Global Development Group. PL/pgSQL: основные операторы','https://www.postgresql.org/docs/17/plpgsql-statements.html','PostgreSQL 17 Documentation'),
('PostgreSQL Global Development Group. PL/pgSQL: курсоры','https://www.postgresql.org/docs/17/plpgsql-cursors.html','PostgreSQL 17 Documentation'),
('PostgreSQL Global Development Group. Функции и операторы для массивов','https://www.postgresql.org/docs/17/functions-array.html','PostgreSQL 17 Documentation'),
('MongoDB, Inc. Оператор обновления $addToSet','https://www.mongodb.com/docs/manual/reference/operator/update/addtoset/','MongoDB Manual'),
('MongoDB, Inc. Оператор запроса $elemMatch','https://www.mongodb.com/docs/manual/reference/operator/query/elemmatch/','MongoDB Manual')]
for i,(title,url,site) in enumerate(source_data,1):
 add(p(f'{i}. {title} // {site}. — URL: {url} (дата обращения: 28.11.2026). — Текст: электронный.'))
meta=dict(work_no=4,student_label='Студент группы ИКМО-06-25',student_name='Ботоев В. П.',discipline='Системы управления реляционными и нереляционными базами данных',template='template/reference.docx',output='report/ИКМО-06-25_БотоевВП_ПР4.docx')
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

for shape in d.inline_shapes:
    blip=shape._inline.find('.//'+qn('a:blip'))
    if blip is None:continue
    rid=blip.get(qn('r:embed'));part=d.part.related_parts.get(rid)
    if part is None or 'image' not in part.content_type:continue
    # Title emblem is kept intact; screenshot dimensions are much wider.
    from PIL import Image
    import io
    iw,ih=Image.open(io.BytesIO(part.blob)).size
    if iw<1000:continue
    fill=shape._inline.find('.//'+qn('pic:blipFill'))
    rect=OxmlElement('a:srcRect')
    if iw==1426: # DBeaver: query and result grid
        crop=dict(l=0,t=9000,r=33000,b=24000)
    else: # Compass: main working area; keep results and connection title
        crop=dict(l=21000,t=8000,r=3000,b=28000)
    for k,v in crop.items():rect.set(k,str(v))
    fill.insert(1,rect)
    shape.height=int(shape.width*(ih*(1-(crop['t']+crop['b'])/100000))/(iw*(1-(crop['l']+crop['r'])/100000)))
# References use the same readable body typography with a hanging indent.
from docx.shared import Cm
in_sources=False
for para in d.paragraphs:
    if para.text=='СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ' or para.text=='Список использованных источников':
        in_sources=True;continue
    if in_sources and para.text:
        para.paragraph_format.alignment=0
        para.paragraph_format.first_line_indent=Cm(-.75)
        para.paragraph_format.left_indent=Cm(.75)
        para.paragraph_format.line_spacing=1.15
        para.paragraph_format.space_after=Pt(10)
        for run in para.runs:run.font.name='Times New Roman';run.font.size=Pt(14)
d.save(path)

print(path)
