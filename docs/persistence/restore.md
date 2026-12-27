# Loading and restoring state

[All topics](../README.md)

Loading reads the file into Python. Restoring applies its contents to a live database. Separating these operations lets tests exercise recovery without disk access.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `load()` | Decode the saved snapshot. |
| `isinstance(obj, dict)` | Check the snapshot type before calling dictionary methods. |
| `snapshot.get("data")` | Retrieve the values section for validation. Check expires in the same way. |
| `restore(snapshot)` | Build independent replacement dictionaries, discard stale entries and install the recovered state. |

## Example

`json.load(f)` rebuilds a Python object from the file. A saved snapshot has two top-level entries.

```json
{
  "data": {"name": "Art", "session": "abc"},
  "expires": {"session": 1700000100.0}
}
```

**Bug encountered.** Reading `result["name"]` raised `KeyError` because the key lives inside `result["data"]`. The correct assertion is `assert result["data"]["name"] == "Art"`.

`StorageEngine.restore()` checks that the snapshot and its two sections are dictionaries. It builds replacement state from copies and discards expired keys. Replacing the existing state prevents unrelated keys from an earlier database surviving the restore.

```python
def test_restore_is_independent(db):
    db.set("old", "discard me")
    snapshot = {"data": {"name": "Art"}, "expires": {}}
    db.restore(snapshot)
    snapshot["data"]["name"] = "George"

    assert db.get("name") == "Art"
    assert db.get("old") is None
```

The assignment uses `=`. Using `==` here would only compare the strings and leave the snapshot unchanged, so the test could pass even if the engine shared the original dictionary.

Next → [TTL across restarts](ttl-across-restarts.md)
