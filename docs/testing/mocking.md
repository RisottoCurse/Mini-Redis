# Mocking clocks and failures

[All topics](../README.md)

A mock temporarily replaces a dependency with controlled behaviour. Mini-Redis tests can jump to an expiry boundary or reproduce a failed disk operation without waiting or changing actual permissions.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `patch(target)` | Temporarily replace the object where the code looks it up. A with block restores it on exit. |
| `return_value` | Supply a fixed reading from a clock. |
| `side_effect` | Raise a specific exception when the patched function runs. |
| `exc_info.value` | Retrieve the exception instance captured by pytest. |
| `is` | Check that the original exception object reached the caller. |

## Example

This test assumes persistence.py calls os.replace through the os module. If it imports replace directly, patch mini_redis.persistence.replace instead.

```python
from unittest.mock import patch
import pytest
from mini_redis.persistence import PersistenceManager

def test_first_save_fails_cleanly(tmp_path):
    path = tmp_path / "dump.json"
    manager = PersistenceManager(path)
    error = PermissionError("Permission denied")
    with patch("mini_redis.persistence.os.replace", side_effect=error):
        with pytest.raises(PermissionError) as exc_info:
            manager.save({"data": {"name": "Art"}, "expires": {}})

    assert exc_info.value is error
    assert str(exc_info.value) == "Permission denied"
    assert not path.exists()
    assert not any(tmp_path.iterdir())
```

## What to watch for

The last assertion catches leftover temporary files. In a separate test with an existing dump, assert that its original contents survive the failed save.

Next → [Time to live and lazy expiration](../expiration/ttl.md)
