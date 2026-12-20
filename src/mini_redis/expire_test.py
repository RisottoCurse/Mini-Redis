import time
from mini_redis.storage import StorageEngine

db = StorageEngine()

db.set("name", "Alice")
db.set("session", "abc123")

print("Missing Key: ", db.ttl("missing"))
print("Permanent Key: ", db.ttl("name"))


db.expire("session", 5)

for _ in range(7):
    print("Session TTL:", db.ttl("session"))
    time.sleep(1)

print("Session value:", db.get("session"))

print("Database size:", db.size())
