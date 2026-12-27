# Snapshots and copying

[All topics](../README.md)

A snapshot captures the live database at one point in time. Saving a reference to a mutable dictionary would allow later commands to change what gets written to disk.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `snapshot()` | Capture live values and serialisable deadlines together. |
| `_purge_all_expired()` | Exclude stale entries before capture. |
| `with self._lock:` | Keep related dictionaries consistent during the copy. |
| `dict.copy()` | Copy the outer dictionary so later assignments do not modify the saved state. |

## Example

`StorageEngine.snapshot()` acquires the storage lock, purges expired keys and builds independent dictionaries. The lock keeps values and deadlines consistent during capture. The copy allows the engine to resume serving commands while the persistence layer writes the snapshot.

```python
db.set("name", "Art")
snapshot = db.snapshot()
db.set("name", "George")

assert snapshot["data"]["name"] == "Art"
```

Returning `self._data` directly would let later writes change the snapshot. A shallow `dict.copy()` is enough here because strings and numeric deadlines are immutable. Mutable values would require reviewing that choice.

Next → [JSON serialisation](json.md)
