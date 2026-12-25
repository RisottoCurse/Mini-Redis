import time 

from mini_redis.storage import StorageEngine
from mini_redis.expiration import ExpirationWorker

db = StorageEngine()

db.set("name", "Ash")
db.set("city", "London")

db.expire("name", 3)

worker = ExpirationWorker(db, 1.0)
worker.start()

print("Before expiration:")
print(db._data)
print(db._expires)

time.sleep(5)

print("After expiration:")
print(db._data)
print(db._expires)
