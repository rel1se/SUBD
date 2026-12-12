const database = db.getSiblingDB('botoev_5');
print('MongoDB ' + db.version() + '; database = ' + database.getName());
database.departments.updateOne({_id: 1}, {$set: {name: 'ИиППО'}}, {upsert:true});
database.student_groups.updateOne({_id:1}, {$set: {name:'ИКМО-06-25',department_id:1}}, {upsert:true});
database.teachers.updateOne({_id:1}, {$set: {full_name:'Маличенко С. В.',department_id:1}}, {upsert:true});
database.disciplines.updateOne({_id:1}, {$set: {name:'СУ реляционными и нереляционными БД',department_id:1}}, {upsert:true});
database.students.updateOne({_id:1}, {$set: {full_name:'Ботоев В. П.',group_id:1,status:'active'}}, {upsert:true});
database.grade_sheets.updateOne({_id:1}, {$set: {discipline_id:1,teacher_id:1,assessed_at:ISODate('2026-11-28'),entries:[{student_id:1,grade:5}]}}, {upsert:true});
database.timetable.updateOne({_id:1}, {$set: {group_id:1,discipline_id:1,teacher_id:1,starts_at:ISODate('2026-11-28T07:40:00Z'),room:'А-301'}}, {upsert:true});
print('Коллекции предметной области');
printjson(database.getCollectionNames());
print('db.serverStatus().storageEngine');
const status = database.serverStatus();
printjson(status.storageEngine);
print('db.serverStatus().wiredTiger.log — selected counters');
const log = status.wiredTiger.log;
for (const key of ['log bytes written','log write operations','log sync operations']) {
  print(key + ' = ' + log[key]);
}
print('getDefaultRWConcern');
printjson(db.adminCommand({getDefaultRWConcern:1}));
print('updateOne, writeConcern {w:"majority",j:true,wtimeout:5000}');
printjson(database.students.updateOne({_id:1},{$set:{status:'academic_leave'}},
  {writeConcern:{w:'majority',j:true,wtimeout:5000}}));
print('find, readConcern majority');
printjson(database.students.find({_id:1}).readConcern('majority').toArray());
print('getCmdLineOpts');
printjson(db.adminCommand({getCmdLineOpts:1}).parsed);
