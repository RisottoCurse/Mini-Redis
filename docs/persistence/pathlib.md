# Paths and file handling

[All topics](../README.md)

A Path represents a filesystem location. Constructing one does not create a file. The persistence manager uses the destination path to prepare directories and locate the snapshot.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `Path(...)` | Build a path from strings or existing paths. |
| `path.parent` | Access the containing directory. It is a property, so path.parent() fails. |
| `mkdir(parents=True, exist_ok=True)` | Create missing parent directories and allow an existing directory. |
| `path.open(...)` | Open a text stream with an explicit mode and encoding. |
| `path.exists()` | Check whether the destination exists after a save attempt. |
| `path.iterdir()` | Iterate over directory contents to find leftover files. |
| `path.unlink(missing_ok=True)` | Remove a temporary file and tolerate an already absent file. |

## Example

This pytest example writes only inside its temporary directory.

```python
def test_file_round_trip(tmp_path):
    path = tmp_path / "state" / "dump.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        f.write("{}")
    with path.open("r", encoding="utf-8") as f:
        assert f.read() == "{}"
```

## What to watch for

Opening a file in write mode truncates existing contents immediately. Use [atomic replacement](atomic-writes.md) when the previous dump needs protection.

Next → [Loading and restoring state](restore.md)
