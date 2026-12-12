const u=db.getSiblingDB('botoev_5');
printjson(u.runCommand({connectionStatus:1}).authInfo);
print('Студентов доступно: '+u.students.countDocuments());
let denied=false;
try {u.students.updateOne({_id:1},{$set:{status:'academic_leave'}});}
catch(e){if(e.code!==13)throw e;denied=true;print('Ожидаемый отказ UPDATE: Unauthorized (13)');}
if(!denied)throw Error('Reader unexpectedly allowed to write');
print('Проверка MongoDB reader пройдена');
