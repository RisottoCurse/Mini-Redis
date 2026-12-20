import pytest
import time
from mini_redis.storage import StorageEngine
from unittest.mock import patch


@pytest.fixture
def db() -> StorageEngine:
    return StorageEngine()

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