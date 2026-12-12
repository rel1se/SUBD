const u=db.getSiblingDB('botoev_5');
print('Выдача роли read пользователю botoev_reader');
printjson(u.runCommand({grantRolesToUser:'botoev_reader',roles:[{role:'read',db:'botoev_5'}]}));
print('Выдача роли readWrite пользователю botoev_writer');
printjson(u.runCommand({grantRolesToUser:'botoev_writer',roles:[{role:'readWrite',db:'botoev_5'}]}));
print('Фактически назначенные роли');
printjson(u.getUsers().users.map(x=>({user:x.user,roles:x.roles})));
