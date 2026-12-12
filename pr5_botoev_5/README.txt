ПРАКТИЧЕСКАЯ РАБОТА 5 — Ботоев В. П., ИКМО-06-25, вариант 5

ЗАПУСК
Требуются Docker Desktop с Linux-контейнерами и Python 3.11+.
Полностью распакуйте папку проекта. Из PowerShell в ней:
  .\run.ps1
Либо .\run.ps1 -Python 'C:\путь\python.exe'
В первый раз нужен интернет для Docker-образов. Драйверы Python не нужны.
Создаётся отдельный проект pr5_botoev_5 и новые постоянные тома.
Предыдущие работы не требуются: bootstrap содержит исходную схему, функции
и историю 3003 оценок. Стенд проверен при первоначальном создании пустых томов.
Остановка с сохранением данных: docker compose stop

ПОДКЛЮЧЕНИЯ
PostgreSQL 127.0.0.1:55437, база botoev_5, схема botoev_5.
postgres / pr5_local_password
botoev_reader / pr5_reader_password
botoev_editor / pr5_editor_password
MongoDB 127.0.0.1:27027, база botoev_5, авторизация включена.
pr5_admin / pr5_admin_password — authenticationDatabase admin.
botoev_reader / pr5_reader_password — authenticationDatabase botoev_5.
botoev_writer / pr5_writer_password — authenticationDatabase botoev_5.
Эти пароли предназначены для локального учебного стенда.
Другие порты задаются PR5_PG_PORT и PR5_MONGO_PORT перед запуском.

СОСТАВ
report — готовый отчёт; screenshots — 4 исходных снимка DBeaver.
sql/01_exceptions.sql — обновлённая student_card, P0002 и P0003.
sql/02_business_rule.sql — правило активного студента, UC001.
sql/03_triggers.sql — BEFORE-проверка и AFTER-аудит.
sql/04_debug_bug.sql — намеренная ошибка счётчика, 1002 вместо 1001.
sql/05_debug_fix.sql — исправление и RAISE DEBUG, итог 1001.
sql/06_roles.sql — роли, GRANT, RLS и teacher_access.
sql/07_verify.sql — проверка исключений, аудит INSERT/UPDATE/DELETE.
sql/08_reader_test.sql и 09_editor_test.sql — реальные подключения ролей.
mongo — создание пользователей и проверка read/readWrite.
logs — фактический вывод всех проверок, включая запрет анонимного чтения.
bootstrap — данные и функции предыдущей работы; template — исходные материалы.

ПРОВЕРКИ
Reader PostgreSQL видит только преподавателя 1, editor — преподавателя 2.
У reader нет UPDATE; editor меняет свои строки, чужие не видит.
INSERT чужого преподавателя запрещён WITH CHECK политики RLS.
Тест редактора завершается ROLLBACK. Проверочный INSERT/UPDATE/DELETE
отдельной ведомости сохраняет три записи истории, исходную ведомость удаляет.
Повторный запуск не дублирует историю оценок, но журналы вызовов и аудит
могут увеличиться. Финальная функция счётчика всегда исправлена.
MongoDB reader читает 3 документа и получает код 13 при записи; writer
меняет навыки, но не может создавать пользователей. Навыки восстанавливаются.

ПЕРЕСБОРКА ОТЧЁТА
python -m pip install -r requirements.txt
python scripts/build_report.py
.\scripts\finalize_report.ps1
Последняя команда требует Word. Скриншоты при повторном запуске автоматически
не снимаются: в отчёте остаются изображения сохранённого выполнения.
