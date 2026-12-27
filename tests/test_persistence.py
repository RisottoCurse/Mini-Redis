from mini_redis.storage import StorageEngine
from unittest.mock import patch
from mini_redis.persistence import PersistenceManager
import json
import pytest

@pytest.fixture
def db() -> StorageEngine:
    return StorageEngine()

def test_snapshot_is_independent_from_db(db):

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

    with (
        patch("mini_redis.storage.time.monotonic", return_value=1000.0),
        patch("mini_redis.storage.time.time", return_value=1700000000.0)
    ):
        
        db.set("name", "Art")
        db.expire("name", 10)
        snapshot = db.snapshot()

    assert snapshot["expires"]["name"] == 1700000010.0
    

def test_snapshot_excludes_expired_keys(db):
    with patch("mini_redis.storage.time.monotonic", return_value = 1000.0):
        db.set("name", "Art")
        db.expire("name", 10)

    with patch("mini_redis.storage.time.monotonic", return_value = 1010.0):
        snapshot = db.snapshot()

    assert "name" not in snapshot["data"]
    assert "name" not in snapshot["expires"]


def test_snapshot_is_independent(db):
    with (
        patch("mini_redis.storage.time.monotonic", return_value=1000.0),
        patch("mini_redis.storage.time.time", return_value=1700000000.0)
    ):

        db.set("name", "Art")
        db.expire("name", 10)
        snapshot = db.snapshot()

        assert snapshot["expires"]["name"] == 1700000010.0

def test_snapshot_mutation_does_not_affect_db(db):

    with (
        patch("mini_redis.storage.time.monotonic", return_value=1000.0),
        patch("mini_redis.storage.time.time", return_value=1700000000.0)
    ):

        db.set("name", "Art")
        db.expire("name", 10)

        snapshot = db.snapshot()

        snapshot["data"]["name"] = "Bob"
        snapshot["expires"]["name"] = 1700000010.0

        assert db.get("name") == "Art"
        assert db.ttl("name") == 10

    
def test_db_mutation_does_not_affect_snapshot(db):

    with (
        patch("mini_redis.storage.time.monotonic", return_value=1000.0),
        patch("mini_redis.storage.time.time", return_value=1700000000.0)
    ):
        
        db.set("name", "Art")
        db.expire("name", 10)

        snapshot = db.snapshot()

        db.set("name", "Bob")
        db.expire("name", 50)

        assert snapshot["data"]["name"] == "Art"
        assert snapshot["expires"]["name"] == 1700000010.0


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
    with (
            patch("mini_redis.storage.time.monotonic", return_value=1000.0),
            patch("mini_redis.storage.time.time", return_value=1700000000.0)
        ):

        snapshot = {
            "data": {"name": "Art"},
            "expires": {"name": 1700000010.0}
        }

        db.restore(snapshot)

        # Modify the original snapshot
        snapshot["data"]["name"] = "Vandelay"
        snapshot["expires"]["name"] = 1700000050.0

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
        patch("mini_redis.storage.time.time", return_value=1700000000.0)
    ):
        db.set("name", "Art")
        db.expire("name", 60)

        snapshot = db.snapshot()

        assert snapshot["data"]["name"] == "Art"
        assert snapshot["expires"]["name"] == 1700000060.0


# Verify that creating a snapshot does not modify the internal expiration dictionary
def test_snapshot_preserves_internal_expiry(db):

    with (
        patch("mini_redis.storage.time.monotonic", return_value=1000.0),
        patch("mini_redis.storage.time.time", return_value=1700000000.0)
    ):
        db.set("name", "Art")
        db.expire("name", 60)

        internal_exp = db._expires["name"]

        snapshot = db.snapshot()

        assert internal_exp == 1060.0
        assert snapshot["expires"]["name"] == 1700000060.0
        assert db.ttl('name') == 60

    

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

    with (
        patch("mini_redis.storage.time.monotonic", return_value=1000.0),
        patch("mini_redis.storage.time.time", return_value=1700000000.0)
    ):
        
        snapshot = {
            "data": {"name": "Art"},
            "expires": {"name": 1700000060.0}
        }

    with (
        patch("mini_redis.storage.time.monotonic", return_value=1080.0),
        patch("mini_redis.storage.time.time", return_value=1700000080.0)
    ):
        
        # convert back to monotonic time
        db.restore(snapshot)

        assert "name" not in db._data
        assert "name" not in db._expires

        assert db.get("name") is None
        assert db.ttl("name") == -2
        assert db.size() == 0


# Permanent keys survive restarts
def test_restore_preserves_permanent_keys(db):

    snapshot = {
        "data": {"name": "Art"},
        "expires": {}
    }

    with (
        patch("mini_redis.storage.time.monotonic", return_value=500.0),
        patch("mini_redis.storage.time.time", return_value=1700005000.0)
    ):
        db.restore(snapshot)

        assert db.get("name") == "Art"
        assert db.ttl("name") == -1
        assert "name" not in db._expires
        assert db.size() == 1

# Verify that a key is considered expired when its remaining lifetime is exactly zero.
def test_restore_exact_expiration_boundary(db):
    
    snapshot = {
        "data": {"name": "Art"},
        "expires": {"name": 1700000060.0}
    }

    with (
        patch("mini_redis.storage.time.monotonic", return_value=100.0),
        patch("mini_redis.storage.time.time", return_value=1700000060.0)
    ):
        db.restore(snapshot)

        assert "name" not in db._data
        assert "name" not in db._expires

        assert db.get("name") is None
        assert db.ttl("name") == -2
        assert db.size() == 0
    
# Verify that restoration correctly handles multiple keys with different expiration conditions simultaneously.
def test_restore_mixed_keys(db):
    
    snapshot = {
        
        "data": {
            "name": "Art",
            "city": "London",
            "country": "UK"
        },

        "expires": {
            "name": 1700000060.0,
            "city": 1700000200.0
        }
    }

    with (
        patch("mini_redis.storage.time.monotonic", return_value=500.0),
        patch("mini_redis.storage.time.time", return_value=1700000100.0)
    ):
        db.restore(snapshot)

        # expired key
        assert "name" not in db._data
        assert "name" not in db._expires
        assert db.get("name") is None
        assert db.ttl("name") == -2
     
        # active key
        assert db.get("city") == "London"
        assert db.ttl("city") == 100
        assert db._expires["city"] == 600

        # permanent key
        assert db.get("country") == "UK"
        assert db.ttl("country") == -1
        assert "country" not in db._expires

        # database integrity
        assert db.size() == 2
        assert len(db._expires) == 1
    
# Verify that multiple save and restore cycles never reset or extend the original expiration time.
def test_multiple_restarts_preserve_ttl(db):

    # Stage 1: Initial database
    with (
        patch("mini_redis.storage.time.monotonic", return_value=1000.0),
        patch("mini_redis.storage.time.time", return_value=1700000000.0)
    ):
        db.set("name", "Art")
        db.expire("name", 100)

        assert db.ttl("name") == 100

        snapshot1 = db.snapshot()

        assert db._expires["name"] == 1100.0
        assert snapshot1["expires"]["name"] == 1700000100.0

    # Stage 2: First restart after 30 seconds
    with (
        patch("mini_redis.storage.time.monotonic", return_value=15.0),
        patch("mini_redis.storage.time.time", return_value=1700000030.0)
    ):
        db2 = StorageEngine()

        db2.restore(snapshot1)

        assert db2.get("name") == "Art"
        assert db2.ttl("name") == 70
        assert db2._expires["name"] == 85.0

        snapshot2 = db2.snapshot()

        assert snapshot2["expires"]["name"] == 1700000100.0

    # Stage 3: Second restart after another 40 seconds
    with (
        patch("mini_redis.storage.time.monotonic", return_value=5.0),
        patch("mini_redis.storage.time.time", return_value=1700000070.0)
    ):
        db3 = StorageEngine()

        db3.restore(snapshot2)

        assert db3.get("name") == "Art"
        assert db3.ttl("name") == 30
        assert db3._expires["name"] == 35.0

        snapshot3 = db3.snapshot()

        assert snapshot3["expires"]["name"] == 1700000100.0

    # Stage 4: Original expiration reached

    with (
        patch("mini_redis.storage.time.monotonic", return_value=35.0),
        patch("mini_redis.storage.time.time", return_value=1700000100.0)
    ):
        
        assert db3.get("name") is None
        assert db3.ttl("name") == -2
        assert db3.size() == 0
        






    



    

