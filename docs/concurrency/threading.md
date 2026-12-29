# Threading and the expiration worker

[All topics](../README.md)

A thread is a sequence of instructions running inside a process. Threads share memory. In Mini-Redis the main thread can wait for CLI input while a second thread periodically removes expired keys from the same engine.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `threading.Thread(target=self._run)` | Prepare a thread with a callable. Passing self._run() would execute the method immediately in the caller. |
| `start()` | Begin running the target on the new thread. Each Thread object can start only once. |
| `_run()` | Implement the worker loop that waits and periodically purges expired entries. |
| `is_alive()` | Check whether a started thread is still running. This alone cannot prove cleanup occurred. |
| `stop()` | Ask the Mini-Redis worker to finish. This is a method on ExpirationWorker. |
| `join()` | Block the calling thread until the target thread finishes, or until an optional timeout elapses. |

## Example

The worker and CLI share db. A 0.1-second interval controls how often the worker checks for expired keys. The session itself lives for one second.

```python
from mini_redis.storage import StorageEngine
from mini_redis.expiration import ExpirationWorker

db = StorageEngine()
worker = ExpirationWorker(db, interval=0.1)
worker.start()
try:
    db.set("session", "abc")
    db.expire("session", 1)
    input("Press Enter to shut down ")
finally:
    worker.stop()
```

## What to watch for

Calling join() immediately after start() would block the CLI while the worker waits for a stop signal. During shutdown, signal first and join second. See [events](events.md) and [locks](locks.md).

Next → [Locks and thread safety](locks.md)
