db = db.getSiblingDB("admin");

db.createUser({
  user: "writer_user",
  pwd: "writer_pwd",
  roles: [{ role: "readWrite", db: "medical_db" }]
});

db.createUser({
  user: "reader_user",
  pwd: "reader_pwd",
  roles: [{ role: "read", db: "medical_db" }]
});

print("✅ Utilisateurs MongoDB créés");
