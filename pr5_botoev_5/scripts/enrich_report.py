"""Дополнение пользовательской версии отчёта, без изменения исходных абзацев."""
from pathlib import Path
from copy import deepcopy
import textwrap,shutil
from docx import Document
from docx.shared import Cm,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image,ImageChops
R=Path(__file__).resolve().parents[1]
d=Document(R/'template/revision_reference.docx')
body_sample=next(p for p in d.paragraphs if p.text.startswith('Проверочная функция'))
caption_sample=next(p for p in d.paragraphs if p.style.name=='IMG Caption')
def read(p):return (R/p).read_text(encoding='utf-8-sig')
def normal(s):
 p=d.add_paragraph(style='Normal')
 if body_sample._p.pPr is not None:p._p.insert(0,deepcopy(body_sample._p.pPr))
 p.add_run(s)
 return p._p
def code(n,title,s):
 out=[];lines=[]
 for line in s.splitlines():
  if line.startswith('\\set'):continue
  if line.strip():lines.extend(textwrap.wrap(line,width=92,replace_whitespace=False,drop_whitespace=False) or [' '])
 for start in range(0,len(lines),34):
  p=d.add_paragraph('Листинг '+str(n)+' — '+title if start==0 else 'Продолжение листинга '+str(n))
  p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.keep_with_next=True
  p.paragraph_format.line_spacing=1;p.paragraph_format.space_before=Pt(8);p.paragraph_format.space_after=Pt(0)
  if start:p.paragraph_format.page_break_before=True
  for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(12)
  out.append(p._p)
  p=d.add_paragraph(style='Code');p.add_run('\n'.join(lines[start:start+34]))
  p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.line_spacing=1
  p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(8)
  p.paragraph_format.keep_together=True;p.paragraph_format.keep_with_next=False
  p.paragraph_format.left_indent=Cm(0);p.paragraph_format.right_indent=Cm(0)
  for run in p.runs:run.font.name='Consolas';run.font.size=Pt(9)
  border=OxmlElement('w:pBdr')
  for side in ['top','left','bottom','right']:
   el=OxmlElement('w:'+side);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:space'),'4');border.append(el)
  p._p.get_or_add_pPr().append(border);out.append(p._p)
 return out
def picture(file,title):
 p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Cm(0)
 p.paragraph_format.keep_with_next=True
 shape=p.add_run().add_picture(str(R/file),width=Cm(16.5))
 # Remove unused bottom margin only through native Word cropping.
 im=Image.open(R/file).convert('RGB');bbox=ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox()
 if bbox:
  ratio=max(0,im.height-bbox[3]-10)/im.height
  if ratio>.02:
   rect=OxmlElement('a:srcRect');rect.set('b',str(int(ratio*100000)))
   shape._inline.find('.//'+qn('pic:blipFill')).insert(1,rect)
   shape.height=int(shape.height*(1-ratio))
 cap=d.add_paragraph(style='IMG Caption')
 if caption_sample._p.pPr is not None:
  cap._p.remove(cap._p.pPr);cap._p.insert(0,deepcopy(caption_sample._p.pPr))
 cap.add_run(title);cap.paragraph_format.keep_with_next=False
 return [p._p,cap._p]
def insert_after(anchor,elements):
 current=anchor._p
 for el in elements:current.addnext(el);current=el

anchor=next(p for p in d.paragraphs if p.text.startswith('Проверочная функция exception_demo'))
items=[normal('Перехват выполняется блоком BEGIN … EXCEPTION … END. Внутри student_card SELECT INTO STRICT требует одну строку. Если строк нет, срабатывает WHEN no_data_found; если строк несколько — WHEN too_many_rows. RAISE EXCEPTION формирует понятное сообщение с тем же SQLSTATE, поэтому вызывающая функция тоже может перехватить ошибку по имени условия.')]
s=read('sql/01_exceptions.sql');s=s[s.index('\nEXCEPTION')+1:]
items+=code(1,'Обработчики стандартных исключений в student_card',s)
items+=[normal('Во внешней проверке ошибочный вызов помещён в отдельный вложенный блок. PERFORM запускает функцию без использования её результата. GET STACKED DIAGNOSTICS получает сведения об уже перехваченном исключении: RETURNED_SQLSTATE — код, MESSAGE_TEXT — сообщение, PG_EXCEPTION_DETAIL — подробности, PG_EXCEPTION_HINT — подсказку. Сам GET STACKED DIAGNOSTICS не перехватывает ошибку: перехват выполняет подходящая ветвь WHEN.')]
s=read('sql/10_exception_details.sql');start=s.index('    BEGIN\n        PERFORM');end=s.index('    END;',start)+len('    END;')
items+=code(2,'Вложенный блок EXCEPTION и получение диагностики',s[start:end])
items+=picture('screenshots/05_exception_handlers.png','Ветви WHEN и фактические коды трёх перехваченных исключений')
items+=[normal('Пользовательское исключение UC001 поднимается в assert_student_active через RAISE EXCEPTION USING ERRCODE. Оно проходит из проверки статуса через BEFORE-триггер к вызывающему блоку и перехватывается условием WHEN SQLSTATE \'UC001\'. Операции внутри неуспешного вложенного блока отменяются до входа в обработчик.')]
rule=read('sql/02_business_rule.sql');start=rule.index('    IF v_status');end=rule.index('    END IF;')+len('    END IF;')
check=read('sql/10_exception_details.sql');start2=check.index('    BEGIN\n        UPDATE');end2=check.index('    END;',start2)+len('    END;')
items+=code(3,'Создание UC001 и перехват по SQLSTATE',rule[start:end]+'\n\n'+check[start2:end2])
items+=picture('screenshots/06_exception_diagnostics.png','MESSAGE, DETAIL, HINT и состояние базы после перехвата')
items+=[normal('Повторная проверка вернула P0002, P0003 и UC001. У неоднозначного поиска получен список подходящих e-mail, у бизнес-ошибки — статус academic_leave. После обработки студент снова active, а ведомостей осталось 3003. Проверки ASSERT также подтвердили, что неудачные вызовы не добавили записи в call_log. Новые снимки показывают сохранённый фактический вывод psql в локальной веб-консоли; полные протоколы включены в logs.')]
insert_after(anchor,items)

anchor=next(p for p in d.paragraphs if p.text.startswith('Права таблицы и RLS работают вместе'))
items=[normal('Назначение прав выполнено командами GRANT CONNECT для базы, GRANT USAGE для схемы, GRANT SELECT для reader и editor, а также GRANT INSERT, UPDATE для editor. Право USAGE на последовательность позволяет редактору получать ID новых ведомостей. После выдачи прав запросы к pg_roles и information_schema.role_table_grants подтвердили LOGIN у обеих ролей и фактический набор разрешений.')]
items+=code(4,'Выдача прав PostgreSQL',read('sql/11_grant_evidence.sql').split('SELECT rolname')[0])
items+=picture('screenshots/07_postgres_grants.png','Команды GRANT и проверка назначенных прав PostgreSQL')
items+=picture('screenshots/08_postgres_access.png','Проверка прав и RLS под отдельными пользователями')
items+=[normal('У reader подтверждён только SELECT, UPDATE отклонён с 42501. У editor подтверждены INSERT, SELECT и UPDATE; изменение своей строки дало UPDATE 1, чужой — UPDATE 0. Создание чужой ведомости остановлено WITH CHECK политики RLS. Политика FOR ALL не заменяет GRANT и сама по себе не выдаёт редактору DELETE.')]
insert_after(anchor,items)

anchor=next(p for p in d.paragraphs if p.text.startswith('Reader прочитал три документа'))
items=[normal('Первичное создание пользователей выполняется в mongo/01_users.js. Дополнительный повторяемый сценарий mongo/04_grant_evidence.js явно назначает существующим пользователям read и readWrite через grantRolesToUser и затем выводит фактические роли. Обе команды завершились с ok: 1. Это роли работы с данными, а не права управления учётными записями.')]
items+=code(5,'Назначение ролей MongoDB',read('mongo/04_grant_evidence.js'))
items+=picture('screenshots/09_mongodb_grants.png','Назначение read и readWrite и подтверждение ролей MongoDB')
items+=picture('screenshots/10_mongodb_access.png','Разрешённые действия и отказы Unauthorized в MongoDB')
items+=[normal('Результат проверен отдельными аутентифицированными подключениями: reader прочитал три документа, но не выполнил UPDATE; writer изменил один документ, но не смог вызвать createUser. Отказ с кодом 13 также получен без входа пользователя. Исходный массив навыков после опыта восстановлен.')]
insert_after(anchor,items)
d.core_properties.last_modified_by='Ботоев В. П.'
out=R/'report/ИКМО-06-25_БотоевВП_ПР5.docx';d.save(out);print(out)
