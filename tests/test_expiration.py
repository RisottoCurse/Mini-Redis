import pytest
import threading
from mini_redis.storage import StorageEngine
from mini_redis.expiration import ExpirationWorker
from unittest.mock import patch


@pytest.fixture
def db() -> StorageEngine:
    return StorageEngine()

@pytest.fixture
def worker(db):
    worker = ExpirationWorker(db, interval=0.1)
    worker.start()

    yield worker

    worker.stop()

def test_set_removes_expireation(db):
    # Overwriting a key resets its TTL to -1
    db.set("name", "Art")
    db.expire("name", 10)
    db.set("name", "Vandelay")
    assert db.ttl("name") == -1

def test_delete_removes_expiration(db):
    # Deleting a key removes its expiration metadata
    db.set("name", "Art")
    db.expire("name", 10)
    db.delete("name")
    assert db._is_expired("name") is False

def test_clear_removes_expiration(db):
    # Both dictionaries become empty
    db.set("name", "Art")
    db.expire("name", 10)
    db.clear()
    assert db.size() == 0

def test_expired_key_exists(db):
    # exists() returns False for expired keys
    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art")
        db.expire("name", 10)

    with patch("mini_redis.storage.time.monotonic", return_value = 10010.0):
        assert db.exists("name") is False

def test_expired_key_delete(db):
    # delete() returns 0 for expired keys
    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art")
        db.expire("name", 10)

    with patch("mini_redis.storage.time.monotonic", return_value = 10010.0):
        assert db.delete("name") == 0

def test_expired_key_size(db):
    #	Expired keys are not counted
    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art")
        db.expire("name", 10)

    with patch("mini_redis.storage.time.monotonic", return_value = 10010.0):
        assert db.size() == 0

    
def test_expired_key_not_in_keys(db):
    # Expired keys are excluded from keys()
    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art")
        db.expire("name", 10)

    with patch("mini_redis.storage.time.monotonic", return_value = 1010.0):
        assert "name" not in db.keys()

def test_expiration_reset(db):
    # Calling expire() again replaces the original expiration timestamp
     with patch("mini_redis.storage.time.monotonic", return_value = 100.0):
        db.set("name", "Art")
        db.expire("name", 1000)
        db.expire("name", 2000)

        assert db.ttl("name") == 2000

def test_expire_already_expired_key(db):
    # expire() returns False
    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art")
        db.expire("name", 10)

    with patch("mini_redis.storage.time.monotonic", return_value=1010.0):
        assert db.expire("name", 20) is False

def test_recreate_expired_key(db):
    # Creating an expired key again works without inheriting its old TTL
    with patch("mini_redis.storage.time.monotonic", return_value=1000.0):
        db.set("name", "Art")
        db.expire("name", 10)

    with patch("mini_redis.storage.time.monotonic", return_value=1050.0):
        assert db._is_expired("name") is True

        db.set("name", "Alice")

        assert db.get("name") == "Alice"
        assert db.ttl("name") == -1
        assert db._is_expired("name") is False


def test_set_with_expiration(db):
     # Key has the specified TTL
     with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art", 10)
        assert db.get("name") == "Art"
        assert db.ttl("name") == 10

def test_set_with_expiration_expired(db):
    # Key disappears after expiration
    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art", 10)

    with patch("mini_redis.storage.time.monotonic", return_value=1009.0):
        assert db.get("name") == "Art"
        assert db.ttl("name") == 1

    with patch("mini_redis.storage.time.monotonic", return_value=1050.0):
        assert db.ttl("name") == -2
        assert db.get("name") is None

def test_set_overwrites_expiration(db):
    # New TTL replaces the previous TTL
    with patch("mini_redis.storage.time.monotonic", return_value=1000.0):
        db.set("name", "Art", 10)

    with patch("mini_redis.storage.time.monotonic", return_value=1005.0):
        db.set("name", "Vandelay", 30)
        assert db.ttl("name") == 30

    with patch("mini_redis.storage.time.monotonic", return_value=1010.0):
        assert db.get("name") == "Vandelay"
        assert db.ttl("name") == 25

def test_set_removes_expiration(db):
    # 	Normal SET removes the previous TTL
    with patch("mini_redis.storage.time.monotonic", return_value=1000.0):
        db.set("name", "Art", 10)
        db.set("name", "Vandelay")
        assert db.ttl("name") == -1

    with patch("mini_redis.storage.time.monotonic", return_value=1050.0):
        assert db.get("name") == "Vandelay"
        assert db.ttl("name") == -1

@pytest.mark.parametrize("seconds", [0, -1, -10, -1000])
def test_set_invalid_expiration(db, seconds):
    # Raises ValueError and preserves existing data
    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art", 30)

        with pytest.raises(ValueError):
            db.set("name", "Ash", seconds=seconds)
        assert db.get("name") == "Art"
        assert db.ttl("name") == 30


def test_worker_start(worker):
    assert worker._worker.is_alive()

def test_worker_stops(db):
    worker = ExpirationWorker(db)
    worker.start()

    worker.stop()

    assert not worker._worker.is_alive()


# Zero and negative intervals raise ValueError
@pytest.mark.parametrize("interval", [0, -1, -10, -1000])
def test_worker_invalid_interval(db, interval):
    with pytest.raises(ValueError):
        worker = ExpirationWorker(db, interval=interval)
        worker.start()


# Starting twice raises RuntimeError
def test_worker_double_start(db):
    worker = ExpirationWorker(db)
    worker.start()

    try:
        with pytest.raises(RuntimeError):
            worker.start()
    finally:
        worker.stop()


# Stopping before starting raises RuntimeError
def test_worker_stop_before_start(db):
    worker = ExpirationWorker(db)

    with pytest.raises(RuntimeError):
        worker.stop()


# Stopping twice completes without an exception
def test_worker_double_stop(db):
    worker = ExpirationWorker(db)
    worker.start()

    worker.stop()
    worker.stop()
    assert not worker._worker.is_alive()

# Worker physically removes expired keys
def test_worker_purges_expired_keys(db):
    purge_completed = threading.Event()

    with patch("mini_redis.storage.time") as mock_time:
        mock_time.monotonic.return_value = 1000.0

        db.set("name", "Art", seconds=10)
        assert "name" in db._data
        assert "name" in db._expires

        mock_time.monotonic.return_value = 1010.0

        original_purge = db.purge_expired

        def observed_purge():
            original_purge()
            purge_completed.set()

        with patch.object(db, "purge_expired", new=observed_purge):
            worker = ExpirationWorker(db, interval=60)
            worker.start()

            try:
                assert purge_completed.wait(timeout=2)
            finally:
                worker.stop()

        assert "name" not in db._data
        assert "name" not in db._expires


# Permanent keys remain untouched
def test_worker_preserves_permanent_keys(db):
    purge_completed = threading.Event()

    db.set("name", "Art")
    db.set("city", "London")

    original_purge = db.purge_expired

    def observed_purge():
        original_purge()
        purge_completed.set()

    with patch.object(db, "purge_expired", new=observed_purge):
        worker = ExpirationWorker(db, interval=60)
        worker.start()

        try:
            assert purge_completed.wait(timeout=2)
        finally:
            worker.stop()

    assert db.get("name") == "Art"
    assert db.get("city") == "London"
    assert db.size() == 2




