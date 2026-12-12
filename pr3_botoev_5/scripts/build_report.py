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


add(h1('Цель работы и задачи'),p('Цель работы — освоить серверное программирование PL/pgSQL и сопоставить вычисление агрегатного показателя в PostgreSQL и MongoDB. Вариант 5 «Университет (деканат)». Работа продолжает базу botoev_5 из практической работы № 2.'),p('Задачи: выполнить анонимный блок с циклом и сообщениями; реализовать скалярную, табличную и параметризованную функции, сравнить SQL и PL/pgSQL; создать составной тип; использовать %ROWTYPE и %TYPE; вычислить ту же метрику средствами Aggregation Framework.'))
add(h1('Ход работы'),h2('Среда и тестовые данные'),p('Использованы PostgreSQL 17 и MongoDB 8 в существующем Docker Compose проекте pr2_botoev_5. Порты: 127.0.0.1:55436 и 127.0.0.1:27026. Проект содержит bootstrap предыдущей схемы и данных, поэтому допускает запуск на пустых томах. Для опыта трём ведомостям от 28.11.2026 назначены оценки 5, 4 и 3; эти же значения записаны в документы MongoDB. Все примеры выполнены на реальных серверах.'))
code(1,'Подготовка оценок',read('sql/01_prepare.sql'))
add(h2('Анонимный блок DO'),p('Цикл FOR IN SELECT перебирает строки агрегированного запроса, рассчитывая среднюю оценку каждого студента за ноябрь. RECORD принимает структуру результата запроса. Счётчик увеличивается на каждой итерации. Для средней оценки ниже 4 выводится WARNING, иначе NOTICE.'))
code(2,'Цикл и сообщения PL/pgSQL',read('sql/02_do.sql'))
log=read('logs/02_do.txt');code(3,'Фактические сообщения сервера',log[log.index('psql:'):])
add(p('Выполнено три итерации: Ботоев — 5,00; Иванов — 4,00; Петров — 3,00. При client_min_messages = notice клиент получает оба уровня сообщений. log_min_messages = warning означает, что WARNING также проходит порог серверного журнала. Ошибка EXCEPTION прервала бы выполнение при отсутствии обработчика.'))
add(h2('Скалярные и табличные функции'),p('Созданы пять функций. average_grade возвращает среднюю оценку за полуинтервал [p_from, p_to); пустому периоду соответствует 0, при NULL-аргументе STRICT возвращает NULL. student_results возвращает таблицу средних оценок группы за всё время. count_students поддерживает DEFAULT active. group_students_sql и group_students_pl возвращают одинаковый набор строк students и позволяют сравнить языки реализации. Все функции чтения объявлены STABLE.'))
code(4,'Определения пяти функций',read('sql/03_functions.sql'))
verify=read('logs/05_verify.txt');code(5,'Вызовы и проверка равенства результатов',verify[:verify.index('EXPLAIN (COSTS OFF)')])
add(fig('screenshots/metric.jpg','Запуск скалярных функций в DBeaver',width_cm=16.5),p('Результат average_grade за ноябрь равен (5 + 4 + 3) / 3 = 4,00. Для пустого октября результат 0. count_students(1) эквивалентен вызову с явным active и возвращает 1; для graduated результат 0. Симметричная разность EXCEPT ALL двух реализаций group_students содержит 0 строк.'))
code(6,'Сопоставление планов SQL и PL/pgSQL',verify[verify.index('EXPLAIN (COSTS OFF)'):verify.index('SELECT botoev_5.get_student_brief')])
add(p('В этом запуске SQL-функция встроилась в запрос: план содержит Index Scan using students_pkey с условием id = 1. Реализация PL/pgSQL представлена узлом Function Scan, а внешний фильтр применяется к её результату. Это наблюдение об оптимизации конкретных запросов; сравнение времени на трёх строках не даёт обоснованного вывода о производительности на больших данных. SQL удобен для простых запросов, PL/pgSQL — для ветвлений, переменных и обработки исключений.'))
add(h2('Составной тип и привязка переменных к схеме'),p('Создан независимый тип student_brief из пяти полей. get_student_brief принимает идентификатор и возвращает значение этого типа. student_label принимает составное значение и формирует текст. В первой функции v_student объявлен через students%ROWTYPE, а v_group и v_status — через %TYPE соответствующих столбцов. Значения полей доступны через точку.'))
code(7,'Тип и функции работы с ним',read('sql/04_composite.sql'))
code(8,'Вызовы составного типа и изменение структуры',verify[verify.index('SELECT botoev_5.get_student_brief'):verify.index('DO $$')])
add(fig('screenshots/composite.jpg','Развёрнутая строка student_brief в DBeaver',width_cm=16.5),p('Вернулась строка: студент 1, Ботоев В. П., ИКМО-06-25, active, средняя оценка 5,00. Функция принимает как результат другой функции, так и явно приведённое ROW(...)::botoev_5.student_brief. В транзакции к students добавлен pr3_note; вызов с %ROWTYPE сохранил результат, после чего ROLLBACK отменил изменение схемы. Удаление используемого поля потребовало бы изменения кода.'))
add(h2('Агрегация MongoDB и сравнение результатов'),p('В MongoDB оценки встроены в массив entries документов grade_sheets. $match задаёт тот же полуинтервал дат, $unwind раскрывает массив, $group вычисляет $avg и количество оценок. $facet и $ifNull обеспечивают строку с нулём для пустого периода. Расчёт выполняется в Decimal128. Для положительных оценок прибавление 0,005 с последующим $trunc до двух знаков воспроизводит округление numeric PostgreSQL; стандартный $round MongoDB округляет точную середину к чётному.'))
code(9,'Конвейер и проверки MongoDB',read('mongo/06_aggregation.js'))
code(10,'Результат MongoDB',read('logs/06_aggregation.txt'))
code(11,'Автоматическое сравнение двух СУБД',read('logs/07_comparison.txt'))
add(p('В PostgreSQL логика сохранена в именованной серверной функции. В MongoDB клиентская функция averageGrade формирует и отправляет конвейер на сервер при каждом вызове. Оба вычисления используют одни и те же три оценки и границы периода. Дополнительно проверены пустой период, отсутствие студента и недопустимые границы дат; ожидаемые исключения 22023 перехвачены. Полные команды и результаты находятся в sql, mongo и logs.'))
add(h1('Заключение'),p('Выполнены пять заданий практической работы. Созданы семь функций, составной тип student_brief, анонимный блок с циклом и диагностическими сообщениями. Продемонстрированы DEFAULT, RETURNS TABLE, SETOF, %ROWTYPE и %TYPE. Эквивалентность SQL и PL/pgSQL подтверждена сравнением наборов; планы показали встраивание SQL-функции. PostgreSQL и MongoDB получили среднюю оценку 4,00 по трём ведомостям и 0 для пустого периода.'))
add(h1('Ответы на контрольные вопросы'))
qa=[
('Из каких обязательных и необязательных секций состоит блок PL/pgSQL?','Обязательны BEGIN и END. Необязательны метка, DECLARE для переменных и EXCEPTION для обработчиков. BEGIN/END группируют операторы и сами по себе не открывают и не фиксируют транзакцию.'),
('Чем отличается анонимный блок DO от именованной функции?','DO выполняется однократно и не создаёт постоянную функцию с формальными параметрами и возвращаемым значением. Именованная функция сохраняется в каталоге, имеет сигнатуру и может вызываться из SQL.'),
('В чем разница между RAISE NOTICE, RAISE WARNING и RAISE EXCEPTION?','NOTICE сообщает информацию, WARNING предупреждает и обычно продолжает выполнение. EXCEPTION возбуждает ошибку и прерывает выполнение, если её не перехватить. Доставка сообщений клиенту и в журнал определяется client_min_messages и log_min_messages.'),
('Какие управляющие конструкции поддерживает PL/pgSQL? Перечислите использованные в задании 1.','Поддерживаются IF, CASE, LOOP, WHILE, FOR, FOREACH, EXIT, CONTINUE, RETURN и обработка исключений. В задании 1 использованы FOR IN SELECT и IF/ELSE для выбора уровня сообщения.'),
('Чем FOR IN SELECT отличается от LOOP или WHILE при переборе результата запроса?','FOR выполняет запрос и последовательно присваивает его строки целевой переменной. В LOOP условие завершения задаётся явно, WHILE проверяет логическое условие перед итерацией; для ручного обхода результата обычно потребовались бы курсор, FETCH и проверка FOUND.'),
('Что означает %ROWTYPE и когда его удобно использовать?','Это тип строки существующей таблицы или представления. v_student хранит все поля students и подходит для SELECT s.* INTO v_student без ручного перечисления типов.'),
('Чем %TYPE отличается от явного указания типа столбца?','%TYPE связывает объявление переменной с типом указанного столбца или переменной, уменьшая дублирование схемы. v_group использует тип student_groups.name. Ограничения NOT NULL и DEFAULT столбца при этом не наследуются.'),
('Чем скалярная функция отличается от RETURNS TABLE?','Скалярная функция возвращает одно значение: average_grade возвращает numeric. RETURNS TABLE объявляет именованные выходные столбцы и множество строк; student_results вызывается в FROM и возвращает студентов группы.'),
('Чем RETURNS TABLE отличается от RETURNS SETOF?','RETURNS TABLE задаёт имена и типы выходных столбцов и подразумевает набор строк. SETOF задаёт набор значений существующего типа, в том числе типа строки таблицы. В работе group_students_sql возвращает SETOF botoev_5.students.'),
('Для чего нужны DEFAULT и как их использовать при вызове?','DEFAULT позволяет опустить аргумент. count_students(1) использует active. Можно явно вызвать count_students(1,\'graduated\') либо использовать именованные параметры p_status => \'active\', p_group_id => 1. После параметра с DEFAULT последующие входные параметры также должны иметь значения по умолчанию.'),
('Чем SQL и PL/pgSQL отличаются по оптимизации и применению?','Простая SQL-функция при выполнении условий встраивания может раскрыться во внешний запрос. В нашем EXPLAIN получен Index Scan; PL/pgSQL осталась Function Scan. SQL подходит для декларативной выборки, PL/pgSQL — для процедурной логики с циклами, условиями и исключениями.'),
('Что такое CREATE TYPE AS и чем отличается от строки таблицы?','CREATE TYPE ... AS создаёт именованный составной тип с полями без создания таблицы и хранения строк. Для таблицы PostgreSQL автоматически создаёт её строковый тип. student_brief независим от students и включает вычисленную оценку и название группы.'),
('Как передать составной тип и обратиться к полям?','Можно передать get_student_brief(1) или ROW(...)::botoev_5.student_brief. В функции student_label используются p.full_name, p.group_name и p.average_grade; во внешнем запросе поле читается как (get_student_brief(1)).average_grade.'),
('Что произойдёт при изменении структуры таблицы с %ROWTYPE?','Строковая переменная соответствует структуре таблицы. Добавление неиспользуемого столбца pr3_note не потребовало правки функции — это проверено в транзакции. Удаление или несовместимое изменение поля, к которому код обращается по имени, может потребовать правки.'),
('Как VOLATILE/STABLE/IMMUTABLE влияет на оптимизатор?','VOLATILE допускает изменение результата между вызовами и побочные эффекты, ограничивая оптимизации. STABLE обещает одинаковый результат при одинаковых аргументах в одном операторе и подходит функциям чтения БД. IMMUTABLE обещает зависимость только от аргументов и допускает свёртку констант; так объявлена student_label. Ложно указанный атрибут может привести к неверным результатам оптимизации.'),
('Какой оператор MongoDB использован для метрики задания 5?','$avg в $group вычисляет среднее значений entries.grade после $unwind. $toDecimal задаёт точную десятичную арифметику, $sum: 1 подсчитывает оценки, $match ограничивает даты. $facet вместе с $ifNull обрабатывает отсутствие строк.'),
('Чем стадийный подход MongoDB отличается от хранимой функции PostgreSQL?','Конвейер описывает последовательность преобразований документов и отправляется клиентом на сервер. Хранимая функция является постоянным объектом БД с сигнатурой и серверным телом. В этой работе averageGrade — клиентская JavaScript-функция, а average_grade — объект PostgreSQL.'),
('Приведите результат скалярной функции и объясните расчёт.','average_grade(\'2026-11-01\',\'2026-12-01\') вернула 4,00: три оценки 5, 4 и 3 суммируются в 12 и делятся на 3. round(..., 2) задаёт два десятичных знака, coalesce(..., 0) возвращает 0 при отсутствии оценок.')]
for i,(q,a) in enumerate(qa,1):add(p(f'{i}. {q}',bold=True),p(a))
add(h1('Список использованных источников'),refs('PostgreSQL 17. PL/pgSQL: declarations and control structures. https://www.postgresql.org/docs/17/plpgsql.html','PostgreSQL 17. CREATE FUNCTION. https://www.postgresql.org/docs/17/sql-createfunction.html','PostgreSQL 17. Composite Types. https://www.postgresql.org/docs/17/rowtypes.html','MongoDB. $avg. https://www.mongodb.com/docs/manual/reference/operator/aggregation/avg/','MongoDB. $round. https://www.mongodb.com/docs/manual/reference/operator/aggregation/round/','Whynot830. report-gen. https://github.com/Whynot830/report-gen'))
meta=dict(work_no=3,student_label='Студент группы ИКМО-06-25',student_name='Ботоев В. П.',discipline='Системы управления реляционными и нереляционными базами данных',template='template/reference.docx',output='report/ИКМО-06-25_БотоевВП_ПР3.docx')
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
