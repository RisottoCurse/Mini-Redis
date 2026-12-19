import time
from mini_redis.storage import StorageEngine

db = StorageEngine()

db.set("session", "abc123")
db.expire("session", 2)

print("Before expiration:")
print(db.get("session"))
print(db.exists("session"))

time.sleep(3)

print("After expiration:")
print(db.get("session"))
print(db.exists("session"))