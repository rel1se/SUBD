const u=db.getSiblingDB('botoev_5');
const names=['departments','groups','teachers','disciplines','students','grade_sheets','timetable'];
for(const name of names){
 if(!u.getCollectionNames().includes(name)) u.createCollection(name,{validator:{$jsonSchema:{bsonType:'object',required:['_id'],properties:{_id:{bsonType:'int'}}}}});
}
u.students.createIndex({email:1},{unique:true});
for(let i=1;i<=3;i++){
 const group=i===1?'ИКМО-06-25':'ИКМО-0'+i+'-25';
 const full=['Ботоев В. П.','Иванов И. И.','Петров П. П.'][i-1];
 u.departments.replaceOne({_id:i},{_id:i,code:['IIPPO','MATH','LANG'][i-1],name:['ИиППО','Математика','Иностранные языки'][i-1]},{upsert:true});
 u.groups.replaceOne({_id:i},{_id:i,name:group,department_id:i,curriculum:i<3?[{discipline_id:1,semester:3},{discipline_id:2,semester:3}]:[{discipline_id:3,semester:3}]},{upsert:true});
 u.teachers.replaceOne({_id:i},{_id:i,full_name:'Преподаватель '+i,department_id:i},{upsert:true});
 u.disciplines.replaceOne({_id:i},{_id:i,code:['DB','MATH','ENG'][i-1],name:['Базы данных','Математика','Английский язык'][i-1],credits:Decimal128.fromString(['5.0','4.5','3.0'][i-1])},{upsert:true});
 u.students.replaceOne({_id:i},{_id:i,full_name:full,email:['botoev','ivanov','petrov'][i-1]+'@example.org',group_id:i,status:'active',card:{number:'CARD-2025-'+i,issued_on:ISODate('2025-09-01'),expires_on:ISODate('2029-08-31')}},{upsert:true});
 u.grade_sheets.replaceOne({_id:i},{_id:i,discipline_id:i,teacher_id:i,assessed_on:ISODate('2026-11-28'),entries:[{student_id:i,grade:5}]},{upsert:true});
 u.timetable.replaceOne({_id:i},{_id:i,group_id:i,discipline_id:i,teacher_id:i,starts_at:ISODate('2026-11-28T07:40:00Z'),room:'А-'+(300+i)},{upsert:true});
}
print('Database '+u.getName());
for(const n of names)print(n+': '+u[n].countDocuments());
printjson(u.students.findOne({_id:1}));
printjson(u.groups.findOne({_id:1}));
try {u.students.insertOne({_id:99,email:'botoev@example.org'});} catch(e){print('EXPECTED duplicate email: '+e.code);}
try {u.departments.insertOne({_id:'wrong'});} catch(e){print('EXPECTED validator: '+e.code);}
