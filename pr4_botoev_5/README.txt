ПРАКТИЧЕСКАЯ РАБОТА 4
Ботоев В. П., ИКМО-06-25, вариант 5 «Университет (деканат)»
Преподаватель: Маличенко С. В.

ГОТОВЫЙ ОТЧЁТ
report/ИКМО-06-25_БотоевВП_ПР4.docx
Выполнены все 6 заданий, в том числе массивы PostgreSQL со звёздочкой.
В отчёте 11 реальных скриншотов DBeaver и встроенного mongosh Compass.
Даны ответы только на вопросы 1, 4, 13, 16 и 17, простыми словами.

ЗАПУСК НА ДРУГОМ КОМПЬЮТЕРЕ
Нужны Docker Desktop с Linux-контейнерами и Python 3.11+.
Из PowerShell в полностью распакованной папке:
  .\run.ps1
Другой интерпретатор:
  .\run.ps1 -Python 'C:\путь\python.exe'
Python-драйверы PostgreSQL и MongoDB для запуска не нужны: скрипт использует
docker compose, psql и mongosh внутри контейнеров. При первом запуске нужен
интернет для Docker-образов. Docker Desktop должен быть запущен заранее.
Работа также проверена на новых пустых Docker-томах.

ОКРУЖЕНИЕ
Это продолжение стенда pr2_botoev_5 из работ 2 и 3, с теми же томами.
Если его ещё нет, скрипт создаёт таблицы и документы из bootstrap.
Папки предыдущих работ для запуска не требуются.
PostgreSQL: 127.0.0.1:55436, база botoev_5, схема botoev_5,
пользователь postgres, пароль pr2_local_password.
MongoDB: mongodb://127.0.0.1:27026/botoev_5
При занятых портах задайте перед запуском PR2_PG_PORT и PR2_MONGO_PORT.
Например: $env:PR2_PG_PORT='56436'; $env:PR2_MONGO_PORT='28026'

ЧТО МЕНЯЕТ ЗАПУСК
Добавляет 3000 исторических оценок трём учебным студентам с ON CONFLICT
DO NOTHING; повторный запуск историю не дублирует. Три исходные ведомости
от 28.11.2026 получают оценки 5, 4 и 3. Создаются call_log, 5 функций ПР4,
столбец skills и GIN-индекс. В MongoDB добавляются массивы skills и учебная
ведомость 40004 с двумя элементами entries для проверки elemMatch.
Опыт с push временно создаёт повтор SQL, после проверок исходный массив
восстанавливается. Успешные вызовы student_card накапливаются в журнале.
После ПР4 средняя за всю историю отличается от трёх оценок ноября ПР3.

ФАЙЛЫ
sql/01_history.sql — детерминированная история, всего 3003 оценки.
sql/02_card.sql — журнал, log_call и student_card с SELECT INTO/PERFORM.
sql/03_cursors.sql — явный курсор и курсор с параметром.
sql/04_dynamic.sql — format %I, EXECUTE USING, список допустимых столбцов.
sql/05_arrays.sql — skills, unnest, array_agg, ANY, @>, GIN.
sql/06_verify.sql — сравнение с GROUP BY, ошибки и проверки результатов.
sql/07_demo.sql — короткие запросы для показа в DBeaver.
mongo/07_arrays.js — массивы и проверки push/addToSet/unwind/elemMatch.
logs — реальные команды и вывод, screenshots — полные исходные снимки.
reportgen — исходный генератор, scripts/build_report.py — сборка отчёта.
template — титульный шаблон, задание и предоставленные примеры.

ОТКРЫТЬ КОНСОЛЬ
  docker compose exec postgres psql -U postgres -d botoev_5
  docker compose exec mongo mongosh botoev_5

ПЕРЕСБОРКА ДОКУМЕНТА
  python -m pip install -r requirements.txt
  python scripts/build_report.py
  .\scripts\finalize_report.ps1
Последняя команда требует Microsoft Word и обновляет оглавление.
Скриншоты в готовом отчёте относятся к сохранённому выполнению; при новом
запуске обновляются журналы, но автоматическая съёмка экрана не выполняется.

ОСТАНОВКА БЕЗ ПОТЕРИ ДАННЫХ
  docker compose stop
