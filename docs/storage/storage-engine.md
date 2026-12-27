# Classes and the storage engine

[All topics](../README.md)

A class defines the state and behaviour of an object. Each StorageEngine instance represents one database. The CLI and expiration worker need the same instance for cleanup to affect the keys users create.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `__init__()` | Initialise the instance dictionaries and the lock that protects them. |
| `self._data` | Keep key-value pairs on this particular engine. |
| `set(key, value)` | Create or replace a string and clear a previous expiry. |
| `get(key)` | Retrieve a live value or return None. |
| `exists(key)` | Check whether the key is present and live. |
| `delete(key)` | Remove a value and its deadline together. |
| `keys()` | List live keys after cleanup. |
| `size()` | Count live keys after cleanup. |
| `clear()` | Empty both dictionaries for FLUSHALL. |

## Example

Two instances hold independent data.

```python
from mini_redis.storage import StorageEngine

first = StorageEngine()
second = StorageEngine()
first.set("name", "Art")
assert first.get("name") == "Art"
assert second.get("name") is None
```

## What to watch for

Creating a new engine inside the command loop would lose access to earlier commands’ data. Create one engine before the loop and pass it to the worker.

Next → [Dictionaries and key lookup](dictionaries.md)
