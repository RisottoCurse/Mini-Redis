# JSON serialisation

[All topics](../README.md)

Serialisation converts a Python object to a representation that can be stored. JSON represents the snapshot as an object with data and expires sections. Deserialisation reconstructs Python objects from that text.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `json.dump(snapshot, f)` | Write JSON directly to an open text file. |
| `json.load(f)` | Read JSON from a file and return the decoded object. |
| `json.dumps(snapshot)` | Return JSON text for use in memory. |
| `json.loads(text)` | Decode an existing JSON string. |
| `indent=4` | Format nested fields for inspection. |

## Example

An in-memory round trip demonstrates the structure returned by load().

```python
import json

snapshot = {"data": {"name": "Art"}, "expires": {}}
text = json.dumps(snapshot, indent=4)
result = json.loads(text)
assert result["data"]["name"] == "Art"
assert result == snapshot
```

## What to watch for

Calling `f.write(json.dump(snapshot, f))` raised `TypeError`. The inner call had already written the JSON and returned `None`. Calling `json.dump(snapshot, f, indent=4)` once fixes the error. Use `json.dumps()` when a string is needed.

Next → [Paths and file handling](pathlib.md)
