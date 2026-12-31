# Mini-Redis

A lightweight, in-memory key-value database inspired by Redis, built from scratch in Python.

## 1. What is Redis?

Redis (Remote Dictionary Server) is an in-memory data store commonly used as a database, cache, message broker and streaming engine.

Unlike traditional relational databases, which primarily store data on disk, Redis primarily stores data in memory (RAM). This enables very low-latency reads and writes.

Redis supports several data structures, including:

- Strings
- Lists
- Sets
- Hash maps
- Sorted sets
- Streams

### Common use cases

| Use case | Description |
|---|---|
| Caching | Store frequently accessed data to reduce database queries. |
| Session management | Store user sessions and authentication information. |
| Rate limiting | Control the number of requests a user can make. |
| Leaderboards | Maintain real-time rankings using sorted sets. |
| Message queues | Facilitate asynchronous communication between services. |
| Real-time analytics | Maintain counters and rapidly changing metrics. |
| Distributed systems | Support coordination and communication between services. |

## 2. Problem Definition

Modern applications require fast, reliable and efficient access to data. Traditional disk-based databases may introduce unnecessary latency when accessing frequently requested information.

The objective of this project is to implement a simplified version of Redis that stores and retrieves data in memory, processes client commands over a network and supports multiple simultaneous client connections.

The project will gradually introduce more advanced database and distributed systems concepts.

## 3. Project Objectives

The primary objective is to develop a deeper understanding of Python and software engineering by implementing a database server from first principles.

Rather than using existing database libraries, this project aims to implement the underlying mechanisms that power systems such as Redis.

The objectives are to:

- Build an efficient in-memory key-value store.
- Implement a command-processing engine.
- Develop a TCP-based client-server architecture.
- Implement key expiration and memory management.
- Support concurrent client connections.
- Implement data persistence and recovery.
- Develop unit and integration tests.
- Benchmark performance and scalability.
- Explore distributed systems concepts.

## 4. Technologies

| Technology | Purpose |
|---|---|
| Python | Core implementation |
| socket | TCP networking |
| asyncio | Asynchronous networking and concurrency |
| threading | Thread-based concurrency experiments |
| pytest | Unit and integration testing |
| logging | Application monitoring |
| pathlib | File management |
| time | Key expiration and benchmarking |
| JSON | Initial persistence implementation |
| Docker | Containerisation |
| GitHub Actions | Continuous integration |

The core implementation will primarily use the Python standard library.

## 5. Installation and Setup (macOS)

### Create a virtual environment

Open Terminal in the repository root, the directory containing `pyproject.toml`. Check that your Python version meets the `requires-python` constraint if the file specifies one.

```zsh
python3 --version
python3 -m venv .venv
source .venv/bin/activate
```

### Install Mini-Redis and its dependencies

```zsh
python -m pip install --upgrade pip
python -m pip install -e .
```

The dot refers to the current directory. pip installs Mini-Redis and the dependencies listed under `[project]` in `pyproject.toml`. The `-e` flag installs the package in editable mode, so changes to the Python source take effect the next time you run it.

If `pyproject.toml` defines a `dev` extra under `[project.optional-dependencies]`, use the following command in place of `python -m pip install -e .` to include the development tools. The quotes keep zsh from interpreting the square brackets as a filename pattern.

```zsh
python -m pip install -e ".[dev]"
```

### Verify the installation

Check that Python loads Mini-Redis from your checkout. The printed path should end in `src/mini_redis/__init__.py`.

```zsh
python -c "import mini_redis; print(mini_redis.__file__)"
```

To run the tests, install pytest with `python -m pip install pytest` if the project dependencies did not include it. Then run the suite from the repository root.

```zsh
python -m pytest -q
```

### Return to the project

Run `deactivate` when you finish. In a new Terminal session, return to the repository root and reactivate the existing environment.

```zsh
source .venv/bin/activate
```

## 6. Proposed Architecture

```text
             ┌──────────────┐
             │    Client    │
             └──────┬───────┘
                    │
              TCP Connection
                    │
             ┌──────▼───────┐
             │  TCP Server  │
             └──────┬───────┘
                    │
             ┌──────▼───────┐
             │Command Parser│
             └──────┬───────┘
                    │
             ┌──────▼───────┐
             │Command Engine│
             └──────┬───────┘
                    │
          ┌─────────▼─────────┐
          │ In-Memory Storage │
          └────┬─────────┬────┘
               │         │
        ┌──────▼───┐ ┌───▼─────────┐
        │Expiration│ │ Persistence │
        │ Manager  │ │   Manager   │
        └──────────┘ └─────────────┘
```

## 7. Planned Commands

### Basic commands

| Command | Description |
|---|---|
| PING | Check whether the server is running. |
| SET | Store a key-value pair. |
| GET | Retrieve a value associated with a key. |
| DEL | Delete a key. |
| EXISTS | Check whether a key exists. |
| KEYS | Return keys matching a pattern. |
| FLUSHALL | Delete all stored data. |

### Advanced commands

| Command | Description |
|---|---|
| EXPIRE | Set an expiration time for a key. |
| TTL | Retrieve the remaining lifetime of a key. |
| INCR | Increment an integer value. |
| DECR | Decrement an integer value. |
| LPUSH | Insert an element into a list. |
| LPOP | Remove an element from a list. |
| HSET | Store a field in a hash map. |
| HGET | Retrieve a field from a hash map. |
| SAVE | Persist the database to disk. |
| INFO | Retrieve server statistics. |

### Example interaction

The following illustrates the intended behaviour of the completed application.

```text
mini-redis> PING
PONG

mini-redis> SET name Alice
OK

mini-redis> GET name
"Alice"

mini-redis> SET counter 10
OK

mini-redis> INCR counter
(integer) 11

mini-redis> EXPIRE name 60
(integer) 1

mini-redis> TTL name
(integer) 60

mini-redis> DEL name
(integer) 1

mini-redis> GET name
(nil)
```

## 8. Development Roadmap

### Phase 1 — In-Memory Key-Value Store

- [ ] Implement the storage engine using Python dictionaries.
- [ ] Implement SET, GET, DEL and EXISTS.
- [ ] Handle missing keys.
- [ ] Implement a basic command-line interface.
- [ ] Write unit tests.

### Phase 2 — Command Processing

- [ ] Implement a command parser.
- [ ] Validate command arguments.
- [ ] Implement command dispatch.
- [ ] Introduce custom exceptions.
- [ ] Separate storage logic from command processing.

### Phase 3 — Networking

- [ ] Implement a TCP server using sockets.
- [ ] Implement a TCP client.
- [ ] Send and receive commands over a network.
- [ ] Handle connection establishment and termination.
- [ ] Implement basic RESP (Redis Serialization Protocol).

### Phase 4 — Key Expiration

- [ ] Implement EXPIRE and TTL.
- [ ] Store expiration timestamps.
- [ ] Implement lazy expiration.
- [ ] Implement active expiration.
- [ ] Investigate efficient expiration data structures.

### Phase 5 — Concurrency

- [ ] Support multiple simultaneous clients.
- [ ] Experiment with threading.
- [ ] Understand race conditions and thread safety.
- [ ] Implement asynchronous networking using asyncio.
- [ ] Compare concurrency models.

### Phase 6 — Advanced Data Structures

- [ ] Implement integer operations.
- [ ] Implement lists.
- [ ] Implement sets.
- [ ] Implement hashes.
- [ ] Investigate time and space complexity.

### Phase 7 — Persistence

- [ ] Implement database snapshots.
- [ ] Implement an append-only log.
- [ ] Restore data following a server restart.
- [ ] Investigate data durability and crash recovery.

### Phase 8 — Performance and Memory Management

- [ ] Benchmark read and write throughput.
- [ ] Measure request latency.
- [ ] Measure memory consumption.
- [ ] Implement configurable memory limits.
- [ ] Implement LRU and LFU eviction policies.
- [ ] Identify and optimise performance bottlenecks.

### Phase 9 — Distributed Systems (Optional)

- [ ] Implement primary-replica replication.
- [ ] Synchronise data between servers.
- [ ] Implement heartbeat mechanisms.
- [ ] Explore failure detection.
- [ ] Explore consistent hashing and sharding.
- [ ] Investigate consistency and availability trade-offs.

### Phase 10 — Deployment

- [ ] Containerise the application using Docker.
- [ ] Implement structured logging.
- [ ] Configure GitHub Actions.
- [ ] Complete integration tests.
- [ ] Document performance results.

## 9. Initial Repository Structure

```text
mini-redis/
├── README.md
├── pyproject.toml
├── .gitignore
│
├── src/
│   └── mini_redis/
│       ├── __init__.py
│       ├── main.py
│       ├── storage.py
│       ├── commands.py
│       ├── parser.py
│       ├── server.py
│       ├── client.py
│       ├── expiration.py
│       └── persistence.py
│
├── tests/
│   ├── test_storage.py
│   ├── test_commands.py
│   ├── test_parser.py
│   ├── test_server.py
│   ├── test_expiration.py
│   └── test_persistence.py
│
├── benchmarks/
├── data/
└── docs/
```

## 10. Outcome Will Use

### Python

- Dictionaries, sets, lists and tuples
- Object-oriented programming
- Type annotations
- Abstract classes and protocols
- Decorators
- Exception handling
- Generators and iterators
- Context managers
- Serialisation
- Package management
- Asynchronous programming

### Computer Science

- Hash tables
- Queues and heaps
- Time and space complexity
- Cache eviction algorithms
- Memory management
- Data structures
- Design patterns

### Networking

- TCP/IP
- Client-server architecture
- Socket programming
- Application-layer protocols
- Network buffering
- Message serialisation
- Connection management

### Systems Engineering

- Concurrency and parallelism
- Race conditions
- Locks and synchronisation
- Event loops
- Database persistence
- Crash recovery
- Performance profiling
- Distributed systems fundamentals

### Software Engineering

- Clean architecture
- Separation of concerns
- Unit testing
- Integration testing
- Test-driven development
- Continuous integration
- Version control
- Technical documentation

## 11. Expected Outcome

By the end of the project, Mini-Redis should be a functional, network-accessible, in-memory database capable of handling multiple clients, processing commands, expiring keys and persisting data.

The application should be accompanied by automated tests, performance benchmarks and comprehensive documentation.

Mini-Redis is an educational project and is not intended to replace production Redis or provide full Redis compatibility.

## 12. References

- [Redis Documentation](https://redis.io/docs/latest/)
- [Redis Serialization Protocol](https://redis.io/docs/latest/develop/reference/protocol-spec/)
- [Python Documentation](https://docs.python.org/3/)
- [Python Socket Programming](https://docs.python.org/3/library/socket.html)
- [Python asyncio](https://docs.python.org/3/library/asyncio.html)
- [Pytest Documentation](https://docs.pytest.org/)

## Project Status

**In development — Phase 3: Networking**
