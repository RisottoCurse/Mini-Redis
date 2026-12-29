# Temporary files and atomic writes

[All topics](../README.md)

An atomic replacement changes which file a path refers to in one operation. Readers opening the path see the previous complete snapshot or the new complete snapshot.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `NamedTemporaryFile(...)` | Create a unique file in the destination directory to keep replacement on one filesystem. |
| `delete=False` | Keep the temporary file after closing it. The string "False" is truthy. |
| `Path(f.name)` | Retain a usable path after leaving the with block. |
| `f.flush()` | Push buffered Python output to the operating system. |
| `f.fileno()` | Obtain the integer file descriptor required by fsync. |
| `os.fsync(fd)` | Ask the operating system to synchronise file data to storage. |
| `os.replace(src, dst)` | Publish the completed file at the destination. |

## Example

An illustrative save method for PersistenceManager follows. Keeping the path separate from the stream lets replacement happen after closure.

```python
import json
import os
import tempfile
from pathlib import Path

def save(self, snapshot):
    path = self._filepath
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            suffix=".tmp", delete=False
        ) as f:
            temp_path = Path(f.name)
            json.dump(snapshot, f, indent=4)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp_path, path)
    except Exception:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                pass  # Preserve the original save failure.
        raise
```

## What to watch for

When replacement fails, the old dump should remain readable. Cleanup is best effort and may leave a temporary file if deletion also fails. See [failure tests](../testing/mocking.md). Atomic replacement alone cannot guarantee power-loss durability. Some filesystems also require synchronising the parent directory.
