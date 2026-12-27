# Locks and thread safety

[All topics](../README.md)

A race condition occurs when timing changes the result of two overlapping operations. A lock gives one thread at a time access to a critical section, such as deciding whether to delete a key and then removing it.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `threading.Lock()` | Create a mutual exclusion lock shared by the operations that protect the same state. |
| `acquire()` | Wait until the lock is available and take it. |
| `release()` | Make the lock available again. |
| `with self._lock:` | Acquire on entry and release on exit, including when an exception occurs. |

## Example

Suppose cleanup sees an expired session. The CLI then replaces it with a permanent session. If cleanup acts on its earlier decision, it deletes the fresh value. Keep the check and both removals together. This illustrative helper assumes its caller has not already taken the lock.

```python
def purge_one(self, key):
    with self._lock:
        if self._is_expired(key):
            self._data.pop(key, None)
            self._expires.pop(key, None)
```

## What to watch for

Every writer must use the same lock. With an ordinary Lock, a helper called inside the critical section must avoid acquiring it again or the thread can block itself. Separate calls to set() and expire() can still interleave if each acquires and releases the lock independently.

Next → [Threading events and graceful shutdown](events.md)
