const u=db.getSiblingDB('botoev_5');
u.students.updateOne({_id:1},{$set:{skills:['SQL','Python']}});
u.students.updateOne({_id:2},{$set:{skills:['SQL','MongoDB']}});
u.students.updateOne({_id:3},{$set:{skills:['Python','MongoDB']}});
print('Исходные массивы навыков');
printjson(u.students.find({_id:{$in:[1,2,3]}},{_id:1,full_name:1,skills:1}).sort({_id:1}).toArray());
u.students.updateOne({_id:1},{$push:{skills:'SQL'}});
print('$push добавил повтор SQL');
printjson(u.students.findOne({_id:1},{_id:0,skills:1}));
u.students.updateOne({_id:1},{$addToSet:{skills:'SQL'}});
print('$addToSet не добавил новый повтор, но старый остался');
printjson(u.students.findOne({_id:1},{_id:0,skills:1}));
if(u.students.findOne({_id:1}).skills.length!==3)throw Error('Array length mismatch');
print('$unwind и сборка $push / $addToSet');
printjson(u.students.aggregate([
 {$match:{_id:{$in:[1,2,3]}}},{$unwind:'$skills'},
 {$group:{_id:'$skills',all:{$push:'$full_name'},unique:{$addToSet:'$full_name'}}},
 {$sort:{_id:1}}
]).toArray());
u.grade_sheets.replaceOne({_id:40004},{_id:40004,discipline_id:1,teacher_id:1,
 assessed_on:ISODate('2026-12-02'),
 entries:[{student_id:1,grade:3},{student_id:2,grade:5}]},{upsert:true});
const loose=u.grade_sheets.countDocuments({_id:40004,'entries.student_id':1,'entries.grade':5});
const strict=u.grade_sheets.countDocuments({_id:40004,entries:{$elemMatch:{student_id:1,grade:5}}});
const correct=u.grade_sheets.countDocuments({_id:40004,entries:{$elemMatch:{student_id:1,grade:3}}});
print('elemMatch: разные элементы = '+loose+', один элемент (1,5) = '+strict+', один элемент (1,3) = '+correct);
if(loose!==1||strict!==0||correct!==1)throw Error('elemMatch mismatch');
u.students.updateOne({_id:1},{$set:{skills:['SQL','Python']}});
print('Исходный массив восстановлен. Все проверки MongoDB пройдены.');
