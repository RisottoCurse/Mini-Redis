# Time to live and lazy expiration

[All topics](../README.md)

A time to live (TTL) limits how long a key remains valid. Lazy expiration checks the deadline on access. This keeps reads correct even between background sweeps.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `expire(key, seconds)` | Assign a new deadline to an existing key or delete it immediately for a nonpositive duration. |
| `ttl(key)` | Report seconds remaining, -1 for a permanent key or -2 for a missing key. |
| `_is_expired(key)` | Compare the deadline with the current clock. No deadline means this check returns False. |
| `_purge_if_expired(key)` | Remove a stale value and its deadline before a single-key operation. |
| `_purge_all_expired()` | Clear stale entries before listing, counting or snapshotting the database. |

## Example

If the clock reads `1000` when a key receives a 10-second TTL, the engine stores `1010`. The key expires when `now >= deadline`.

| Operation | Expected behaviour |
| --- | --- |
| `SET session abc EX 10` | Store the value with a 10-second TTL. The duration must be a positive integer. |
| `EXPIRE session 20` | Replace the existing deadline with one 20 seconds from now. |
| `EXPIRE session 0` | Delete the key immediately. Negative durations have the same effect. |
| `TTL session` | Return seconds remaining, `-1` for a permanent key or `-2` for an absent or expired key. |
| `SET session xyz` | Overwrite the value and clear its previous deadline. |

## Example — Reusing an expired key

```python
from unittest.mock import patch

def test_recreated_key_has_no_old_deadline(db):
    with patch("mini_redis.storage.time.monotonic", return_value=1000.0):
        db.set("session", "abc")
        db.expire("session", 10)

    with patch("mini_redis.storage.time.monotonic", return_value=1010.0):
        assert db.ttl("session") == -2
        db.set("session", "xyz")
        assert db.ttl("session") == -1
```

A missing entry in `_expires` means the key has no deadline. The engine still needs to check `_data` to decide whether the key exists.

Next → [Monotonic time and Unix time](clocks.md)
