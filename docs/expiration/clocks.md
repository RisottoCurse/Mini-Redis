# Monotonic time and Unix time

[All topics](../README.md)

A clock reading only has meaning relative to its reference point. Running timers need a stable measure of elapsed time. Saved deadlines need a reference that a later process can interpret.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `time.monotonic()` | Read elapsed seconds from an unspecified origin. System clock adjustments do not move this clock backwards. |
| `time.time()` | Read Unix time in seconds. A saved timestamp can be compared against this clock after a restart. |
| `deadline - now` | Compute remaining lifetime using two readings in the same time system. |

## Example

At monotonic time 1000, a 100-second timer expires at 1100. Thirty seconds later it has 70 seconds left.

```python
from unittest.mock import patch
import time

with patch("time.monotonic", side_effect=[1000.0, 1030.0]):
    deadline = time.monotonic() + 100
    assert deadline - time.monotonic() == 70
```

## What to watch for

Never subtract a monotonic reading directly from a Unix timestamp. Convert via a remaining duration. See [TTL across restarts](../persistence/ttl-across-restarts.md) for a numerical example.

Next → [Threading and the expiration worker](../concurrency/threading.md)
