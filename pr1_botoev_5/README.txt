Практическая работа 1 — Инструментарий и архитектура СУБД
Ботоев В. П., ИКМО-06-25, вариант 5 «Университет (деканат)»
Преподаватель Маличенко С. В.

ГОТОВЫЙ ОТЧЁТ
report/ИКМО-06-25_БотоевВП_ПР1.docx
В документе обновлено оглавление Word. Иллюстрации — реальные снимки pgAdmin,
DBeaver и Compass. Листинги содержат вывод выполненных psql и mongosh.
Исходные протоколы в logs относятся к запуску 28.11.2026.

СОСТАВ ПРОЕКТА
compose.yaml — PostgreSQL 17, MongoDB 8 и pgAdmin 9 с именованными томами.
sql/01_schema.sql — семь таблиц и тестовые данные деканата.
mongo/01_experiment.js — коллекции, serverStatus, writeConcern и readConcern.
scripts/run_experiments.py — два параллельных процесса psql и проверки результатов.
scripts/build_report.py — сборка DOCX из сохранённых протоколов и снимков.
scripts/finalize_report.ps1 — обновление оглавления через установленный Word.
reportgen/ — генератор https://github.com/Whynot830/report-gen
Версия исходного генератора da214089d434d54a66b21d4072434da729e658ae.
template/reference.docx — предоставленный образец, используется для титула.
screenshots/ — исходные скриншоты клиентов.
logs/ — команды, результаты, полный serverStatus и версии образов.

ПОВТОРНЫЙ ЗАПУСК
Требуются Docker Desktop с Linux-контейнерами и Python 3.11 или новее.
Из PowerShell в этой папке выполнить
  .\run.ps1
Можно явно выбрать интерпретатор
  .\run.ps1 -Python 'C:\путь\к\python.exe'
Для запуска самих SQL-опытов сторонние Python-библиотеки не требуются.
Повторные протоколы PostgreSQL сохраняются в runs с отметкой времени.
Изначальные протоколы logs и данные готового отчёта сохраняются для повторной сборки.
Скрипт обновляет тестовые статусы и все оценки ведомостей в базе botoev_5.

ПОДКЛЮЧЕНИЯ
PostgreSQL с хоста — 127.0.0.1, порт 55435, база botoev_5,
пользователь postgres, пароль pr1_local_password.
psql — docker compose exec postgres psql -U postgres -d botoev_5
MongoDB с хоста — mongodb://127.0.0.1:27025/botoev_5?directConnection=true
mongosh — docker compose exec mongo mongosh botoev_5
pgAdmin — http://127.0.0.1:5055
В контейнере pgAdmin сервер PostgreSQL имеет адрес postgres и порт 5432.
При создании регистрации указать Maintenance database botoev_5 и пользователя postgres.
pgadmin-servers.json содержит готовые параметры для импорта.
pgAdmin работает в desktop mode внутри локального контейнера.
Все опубликованные порты привязаны к 127.0.0.1.
MongoDB rs0 содержит один узел. Для локального Compass используется directConnection=true.

ПЕРЕСБОРКА ОТЧЁТА
  python -m pip install -r requirements.txt
  python scripts/build_report.py
  powershell -File scripts/finalize_report.ps1
Для последней команды требуется Microsoft Word. Она обновляет оглавление и номера страниц.
Генератор используется без изменения его исходного кода. Проектный скрипт заменяет
подсказку содержания действующим полем TOC и подставляет группу и ФИО.
Текст отчёта и таблица измерений привязаны к сохранённому запуску в logs.

ОСТАНОВКА
  docker compose stop
Повторный запуск контейнеров с сохранением данных
  docker compose up -d --wait
Данные находятся в Docker-томах проекта pr1_botoev_5 и сохраняются после остановки.
