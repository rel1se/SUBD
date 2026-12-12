const u=db.getSiblingDB('botoev_5');
for(const [name,password,role] of [
 ['botoev_reader','pr5_reader_password','read'],
 ['botoev_writer','pr5_writer_password','readWrite']]){
 if(u.getUser(name)===null)u.createUser({user:name,pwd:password,roles:[{role:role,db:'botoev_5'}]});
}
printjson(u.getUsers().users.map(x=>({user:x.user,roles:x.roles})));
