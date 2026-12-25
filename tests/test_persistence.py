from mini_redis.storage import StorageEngine
from unittest.mock import patch
import pytest

@pytest.fixture
def db() -> StorageEngine:
    return StorageEngine()

def test_snapshot_is_independent(db):

    db.set("name", "Ash")
    snapshot = db.snapshot()

    snapshot["data"]["name"] = "Bob"

    assert db.get("name") == "Ash"


def test_snapshot_empty_database(db):

    snapshot = db.snapshot()

    assert snapshot["data"] == {}
    assert snapshot["expires"] == {}


def test_snapshot_contains_data(db):

    db.set("name", "Art")

    snapshot = db.snapshot()

    assert snapshot["data"] == {"name": "Art"}
    assert snapshot["expires"] == {}


def test_snapshot_contains_expirations(db):

    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art")
        db.expire("name", 10)
        snapshot = db.snapshot()

    assert snapshot["expires"]["name"] == 1010.0
    

def test_snapshot_excludes_expired_keys(db):
    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art")
        db.expire("name", 10)

    with patch("mini_redis.storage.time.monotonic", return_value = 1010.0):
        snapshot = db.snapshot()

    assert "name" not in snapshot["data"]
    assert "name" not in snapshot["expires"]


def test_snapshot_is_independent(db):
    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art")
        db.expire("name", 10)
        snapshot = db.snapshot()
    with patch("mini_redis.storage.time.monotonic", return_value = 1010.0):

        assert snapshot["expires"]["name"] == 1010

def test_snapshot_mutation_does_not_affect_db(db):

    with patch("mini_redis.storage.time.monotonic", return_value=1000.0):
        db.set("name", "Art")
        db.expire("name", 10)

        snapshot = db.snapshot()

        snapshot["data"]["name"] = "Bob"
        snapshot["expires"]["name"] = 2000.0

        assert db.get("name") == "Art"
        assert db.ttl("name") == 10

    
def test_db_mutation_does_not_affect_snapshot(db):
    
    with patch("mini_redis.storage.time.monotonic", return_value=1000.0):
        db.set("name", "Art")
        db.expire("name", 10)

        snapshot = db.snapshot()

        db.set("name", "Bob")
        db.expire("name", 50)

        assert snapshot["data"]["name"] == "Art"
        assert snapshot["expires"]["name"] == 1010.0