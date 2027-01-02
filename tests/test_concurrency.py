import threading
from mini_redis.storage import StorageEngine


def test_concurrent_increment():

    num_threads = 10
    num_increments = 10000

    db = StorageEngine()

    counter = "0"
    db.set("counter", counter)

    # each thread runs 10,000 times the increment function
    def worker():
        for _ in range(num_increments):
            db.increment("counter")
    
    # need to create 10 threads
    # list comprehension: numbers = [i for i in range(10)], [expression for variable in iterable]
    threads = [threading.Thread(target=worker) for _ in range(num_threads)]

    print(f"Type thread: {threads}")

    for thread in threads:
        thread.start()
    
    for thread in threads:
        thread.join()

    assert db.get("counter") == str(num_threads * num_increments)

    