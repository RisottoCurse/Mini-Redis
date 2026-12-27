# Automated testing with pytest

[All topics](../README.md)

A unit test checks one behaviour against a known starting state. pytest discovers test functions, supplies fixtures by parameter name and reports failed expectations.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `@pytest.fixture` | Supply a fresh engine for each test using the default function scope. |
| `assert` | Check a result or a change in state. |
| `@pytest.mark.parametrize` | Run the same test with several independent inputs. |
| `pytest.raises(...)` | Capture an expected exception from the specific call under test. |
| `tmp_path` | Give each test a private temporary directory for file operations. |

## Example

```python
import pytest
from mini_redis.storage import StorageEngine

@pytest.fixture
def db():
    return StorageEngine()

def test_overwrite_preserves_size(db):
    db.set("name", "Art")
    db.set("name", "George")

    assert db.get("name") == "George"
    assert db.size() == 1
```

The first assertion checks the value. The second checks that the overwrite did not increase the number of keys.

Run the suite from the repository root with pytest installed.

```sh
PYTHONPATH=src python3 -m pytest -q
```

```python
@pytest.mark.parametrize("interval", [0, -1, -10, -1000])
def test_invalid_interval(db, interval):
    from mini_redis.expiration import ExpirationWorker
    with pytest.raises(ValueError):
        ExpirationWorker(db, interval=interval)
```

## What to watch for

For a double-start test, start the worker once before entering pytest.raises(RuntimeError). Put only the second start inside the block and stop the worker in finally. This proves which call failed.

Next → [Mocking clocks and failures](mocking.md)
