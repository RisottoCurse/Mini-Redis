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

## 5. Proposed Architecture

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

## 6. Planned Commands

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

## 7. Initial Repository Structure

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

## 8. Outcome Will Use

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

## 9. Expected Outcome

By the end of the project, Mini-Redis should be a functional, network-accessible, in-memory database capable of handling multiple clients, processing commands, expiring keys and persisting data.

The application should be accompanied by automated tests, performance benchmarks and comprehensive documentation.

Mini-Redis is an educational project and is not intended to replace production Redis or provide full Redis compatibility.

## 10. References

- [Redis Documentation](https://redis.io/docs/latest/)
- [Redis Serialization Protocol](https://redis.io/docs/latest/develop/reference/protocol-spec/)
- [Python Documentation](https://docs.python.org/3/)
- [Python Socket Programming](https://docs.python.org/3/library/socket.html)
- [Python asyncio](https://docs.python.org/3/library/asyncio.html)
- [Pytest Documentation](https://docs.pytest.org/)

## Project Status

**In development — Phase 1: In-Memory Key-Value Store**
