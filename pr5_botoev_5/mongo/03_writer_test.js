const u=db.getSiblingDB('botoev_5');
printjson(u.runCommand({connectionStatus:1}).authInfo);
const result=u.students.updateOne({_id:1},{$addToSet:{skills:'MongoDB'}});
printjson(result);
printjson(u.students.findOne({_id:1},{_id:1,full_name:1,skills:1}));
if(result.matchedCount!==1||!u.students.findOne({_id:1}).skills.includes('MongoDB'))throw Error('Writer update failed');
let denied=false;
try {u.createUser({user:'intruder',pwd:'test_only',roles:['readWrite']});}
catch(e){if(e.code!==13)throw e;denied=true;print('Ожидаемый отказ createUser: Unauthorized (13)');}
if(!denied)throw Error('Writer unexpectedly allowed to create users');
u.students.updateOne({_id:1},{$set:{skills:['SQL','Python']}});
print('Исходные навыки восстановлены. Проверка MongoDB writer пройдена');
