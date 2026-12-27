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


def test_load_existing_file(tmp_path):

    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    snapshot = {
        "data": {"name": "Art"},
        "expires": {}
    }

    persistence.save(snapshot)

    assert persistence.load()["data"]["name"] == "Art"


def test_load_missing_file(tmp_path):

    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    assert persistence.load()["data"] == {}
    assert persistence.load()["expires"] == {}
    

def test_load_corrupted_file(tmp_path):
    
    filepath = tmp_path / "dumps.json"
    filepath.write_text("{invalid json}", encoding="utf-8")

    persistence = PersistenceManager(filepath)

    with pytest.raises(ValueError, match="Corrupted database snapshot"):
        persistence.load()

def test_load_empty_snapshot(tmp_path):
    
    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    snapshot = {
        "data": {},
        "expires": {}
    }

    persistence.save(snapshot)

    assert persistence.load()["data"] == {}
    assert persistence.load()["expires"] == {}


def test_restore_valid_snapshot(db):

    snapshot = {
        "data": {"name": "Art", "city": "London"},
        "expires": {}
    }

    db.restore(snapshot)

    assert db.get("name") == "Art"
    assert db.get("city") == "London"
    assert db.size() == 2


def test_restore_empty_snapshot(db):
    
    db.set("name", "Art")

    snapshot = {
        "data": {},
        "expires": {}
    }

    db.restore(snapshot)

    assert db.size() == 0
    assert db.get("name") is None


def test_restore_replaces_existing_data(db):
    
    db.set("name", "Art")
    db.set("city", "London")
    
    snapshot = {
        "data": {"name": "Vandelay"},
        "expires": {}
    }

    db.restore(snapshot)

    assert db.get("name") == "Vandelay"
    assert db.get("city") is None
    assert db.size() == 1


def test_restore_independent_copy(db):
    with patch("mini_redis.storage.time.monotonic", return_value=1000.0):
        snapshot = {
            "data": {"name": "Art"},
            "expires": {"name": 1010.0}
        }

        db.restore(snapshot)

        # Modify the original snapshot
        snapshot["data"]["name"] = "Vandelay"
        snapshot["expires"]["name"] = 1050.0

        # Database should remain unchanged
        assert db.get("name") == "Art"
        assert db.ttl("name") == 10 
    

def test_restore_removes_expired_keys(db):
    
    snapshot = {
        "data": {
            "name": "Art",
            "city": "London",
            "country": "UK"
        },
        "expires": {
            "name": 1010.0,
            "city": 1050.0
        }
    }
    with patch("mini_redis.storage.time.monotonic", return_value=1020.0):

        db.restore(snapshot)

        assert "name" not in db._data
        assert "name" not in db._expires

        assert db.get("city") == "London"
        assert db.ttl("city") == 30

        assert db.get("country") == "UK"
        assert db.ttl("country") == -1

        assert db.size() == 2


#	Snapshot contains Unix timestamps
def test_snapshot_converts_expiry_to_unix(db):

    with (
        patch("mini_redis.storage.time.monotonic", return_value=1000.0),
        patch("mini_redis.storage.time.", return_value=1700000000.0)
    ):
        db.set("name", "Ash")
        db.expire("name", 60)

        snapshot = db.snapshot()

        assert snapshot["data"]["name"] == "Art"
        assert snapshot["expires"]["name"] == 1700000060.0


# Internal monotonic timestamps remain unchanged
def test_snapshot_preserves_internal_expiry(db):


# Remaining TTL accounts for downtime
def test_restore_preserves_remaining_ttl(db):

    snapshot = {
        "data": {"name": "Art"},
        "expires": {"name": 1700000060.0}
    }

    with (
        patch("mini_redis.storage.time.monotonic", return_value=15.0),
        patch("mini_redis.storage.time.time", return_value=1700000040.0)
    ):
        
        db.restore(snapshot)

        assert db.get("name") == "Art"
        assert db.ttl("name") == 20

        
    


    

# Keys expired during downtime are discarded
def test_restore_removes_expired_keys(db):
    pass

# Permanent keys survive restarts
def test_restore_preserves_permanent_keys(db):
    pass	

# Changed monotonic reference is handled correctly
def test_restore_after_system_reboot(db):
    pass	

# A remaining TTL of zero removes the key
def test_restore_exact_expiration_boundary(db):
    pass	

# Repeated restarts do not extend lifetime
def test_multiple_restarts_preserve_ttl(db):
    pass	



    

