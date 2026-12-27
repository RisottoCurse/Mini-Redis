# TTL across restarts

[All topics](../README.md)

Downtime counts towards a key’s lifetime. The snapshot stores a Unix deadline so a restart cannot accidentally give the key its original lifetime again.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `snapshot()` | Convert a remaining duration into an absolute Unix expiry. |
| `restore()` | Subtract the current Unix time and rebuild a local deadline only for positive durations. |
| `data.pop(key, None)` | Discard a key that expired while offline. |

## Example

**Problem.** Saving only the remaining TTL pauses the countdown while the process is offline. Saving a raw monotonic deadline also fails when the clock's reference point changes, for example after a reboot.

Use `time.monotonic()` for running deadlines and `time.time()` for a Unix timestamp that can be interpreted after restart.

```python
# Snapshot
remaining = monotonic_deadline - mono_now
unix_expiry = unix_now + remaining

# Restore with fresh clock readings
remaining = unix_expiry - unix_now
if remaining > 0:
    expires[key] = mono_now + remaining
else:
    data.pop(key, None)
```

## Worked example — Two restarts

A session starts with a 100-second TTL. Each row uses a simulated clock reading. The second restart occurs 50 seconds after the first.

| Event | Unix time | Monotonic time | Remaining TTL | In-memory deadline |
| --- | ---: | ---: | ---: | ---: |
| First snapshot | 1700000000 | 1000 | 100 s | 1100 |
| Restore and save again | 1700000030 | 15 | 70 s | 85 |
| Restore again | 1700000080 | 7 | 20 s | 27 |
| Restore at expiry | 1700000100 | 4 | 0 s | Key discarded |

Both snapshots store **1700000100**. At the first restart, the new deadline is `15 + 70 = 85`. Saving again preserves the same Unix expiry because `1700000030 + 70 = 1700000100`. This assumes the system clock is accurate across restarts.

Next → [Temporary files and atomic writes](atomic-writes.md)
