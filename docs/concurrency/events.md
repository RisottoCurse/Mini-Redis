# Threading events and graceful shutdown

[All topics](../README.md)

An Event holds a shared Boolean flag. A worker can wait for the flag to become true while also scheduling periodic cleanup. This lets a shutdown request interrupt a long wait.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `threading.Event()` | Create a flag initially set to false. |
| `wait(timeout)` | Return True when signalled or False when the timeout expires. |
| `set()` | Set the flag and wake waiting threads. |
| `is_set()` | Inspect the flag without waiting. |
| `join()` | Wait for the worker to exit after signalling it. |

## Example

This small standalone example uses a 60-second interval. Shutdown can complete immediately because set() wakes wait().

```python
from threading import Event, Thread

stop_event = Event()

def run():
    while not stop_event.wait(60):
        print("Run one cleanup pass")

thread = Thread(target=run)
thread.start()
stop_event.set()
thread.join()
assert not thread.is_alive()
```

## What to watch for

If a cleanup pass is already running, the signal does not interrupt it halfway through. The worker can finish the pass and exit at the next check. Calling join() while holding a lock needed by the worker can cause a deadlock.

Next → [Snapshots and copying](../persistence/snapshots.md)
