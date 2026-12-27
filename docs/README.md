# Mini-Redis topic guides

Start with the storage engine or jump to a Python topic. Each guide explains the methods, shows an example and connects it to a database behaviour. Project examples use the Mini-Redis package or the db fixture. Short method excerpts illustrate the design.

## Phase 1 — Storage

- [Classes and the storage engine](storage/storage-engine.md)
- [Dictionaries and key lookup](storage/dictionaries.md)

## Phase 2 — Command processing

- [Command parsing with shlex](cli/cli.md)
- [Input validation and exceptions](cli/validation.md)

## Phase 3 — Testing

- [Automated testing with pytest](testing/pytest.md)
- [Mocking clocks and failures](testing/mocking.md)

## Phase 4 — Expiration and concurrency

- [Time to live and lazy expiration](expiration/ttl.md)
- [Monotonic time and Unix time](expiration/clocks.md)
- [Threading and the expiration worker](concurrency/threading.md)
- [Locks and thread safety](concurrency/locks.md)
- [Threading events and graceful shutdown](concurrency/events.md)

## Phase 5 — Persistence through Stage 5.5

- [Snapshots and copying](persistence/snapshots.md)
- [JSON serialisation](persistence/json.md)
- [Paths and file handling](persistence/pathlib.md)
- [Loading and restoring state](persistence/restore.md)
- [TTL across restarts](persistence/ttl-across-restarts.md)
- [Temporary files and atomic writes](persistence/atomic-writes.md)
