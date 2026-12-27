# Dictionaries and key lookup

[All topics](../README.md)

A dictionary maps unique, hashable keys to values. Mini-Redis uses one dictionary for strings and another for optional deadlines. Looking up one key takes constant time on average.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `data[key] = value` | Insert or overwrite one entry. |
| `data.get(key)` | Return None for an absent key without raising KeyError. |
| `key in data` | Test membership even when the stored value is an empty string. |
| `expires.pop(key, None)` | Remove an optional deadline safely when overwriting a key. |
| `data.items()` | Iterate over key-value pairs. Collect expired keys before changing the dictionary size. |
| `data.copy()` | Make an independent top-level dictionary for a snapshot. |

## Example

```python
from mini_redis.storage import StorageEngine

db = StorageEngine()
assert db.get("name") is None

db.set("name", "")
assert db.get("name") == ""
assert db.exists("name")

db.set("name", "Art")
assert db.get("name") == "Art"
assert db.size() == 1
```

Both `None` and `""` are false in a Python condition. Checking `value is None` preserves the distinction between a missing key and a stored empty string.

Next → [Command parsing with shlex](../cli/cli.md)
