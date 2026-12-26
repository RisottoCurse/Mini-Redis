from mini_redis.storage import StorageEngine
from unittest.mock import patch
from mini_redis.persistence import PersistenceManager
import json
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


def test_save_creates_file(tmp_path):
    
    filepath = tmp_path / "dump.json"

    persistence = PersistenceManager(filepath)

    snapshot = {
        "data": {"name": "Art"},
        "expires": {}
    }

    persistence.save(snapshot)

    assert filepath.is_file()


def test_save_creates_parent_directories(tmp_path):
    filepath = tmp_path / "dump.json"

    persistence = PersistenceManager(filepath)

    snapshot = {
        "data": {"name": "Art"},
        "expires": {}
    }

    persistence.save(snapshot)

    assert filepath.parent.is_dir()


def test_save_correct_contents(tmp_path):
    filepath = tmp_path / "dump.json"

    persistence = PersistenceManager(filepath)

    snapshot = {
        "data": {"name": "Art"},
        "expires": {}
    }

    persistence.save(snapshot)

    contents = filepath.read_text(encoding="utf-8") # returns Python string containing JSON document
    # print(type(contents)) # <class 'str'>

    assert json.loads(contents) == snapshot # json loads() deserialises contents(convers JSON string to dict())


def test_save_overwrites_existing_file(tmp_path):
    filepath = tmp_path / "dump.json"

    persistence = PersistenceManager(filepath)

    snapshot = {
        "data": {"name": "Art"},
        "expires": {}
    }

    persistence.save(snapshot)

    snapshot = {
        "data": {"name": "Vandelay"},
        "expires": {}
    }

    persistence.save(snapshot)

    contents = filepath.read_text(encoding="utf-8")

    assert json.loads(contents)["data"]["name"] == "Vandelay"


def test_save_empty_snapshot(tmp_path):
    filepath = tmp_path / "dump.json"

    persistence = PersistenceManager(filepath)

    snapshot = {
        "data": {},
        "expires": {}
    }

    persistence.save(snapshot)

    assert filepath.is_file()

    
