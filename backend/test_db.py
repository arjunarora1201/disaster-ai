from db import db, check_db
ok = check_db()
print("MongoDB connection:", "OK ✅" if ok else "FAILED ❌")