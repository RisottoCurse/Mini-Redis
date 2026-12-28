from mini_redis.storage import StorageEngine
from mini_redis.persistence import PersistenceManager
from mini_redis.exceptions import SnapshotError

from unittest.mock import patch
from pathlib import Path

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

    with pytest.raises(SnapshotError, match="Invalid JSON"):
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


# ATOMIC FILE WRITES TEST 

def test_save_replace_failure(tmp_path):

    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    original = {
        "data": {"name": "Art"},
        "expires": {}
    }

    updated = {
        "data": {"name": "Vandelay"},
        "expires": {}
    }  

    # Save original database
    persistence.save(original)

    # Simulate replacement failure
    with patch(
        "mini_redis.persistence.os.replace",
        side_effect=OSError("Replacement failed")
    ):
        with pytest.raises(OSError):
            persistence.save(updated)

    # Verify original snapshot survived
    assert persistence.load() == original

    # Verify temporary files were removed
    assert list(tmp_path.glob("*.tmp")) == []



# Verify that saving a snapshot creates a valid JSON file when no previous file exists.
def test_atomic_save_creates_file(tmp_path):
    
    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    snapshot = {
        "data": {"name": "Art"},
        "expires": {}
    }

    assert not filepath.exists()

    persistence.save(snapshot)

    assert filepath.exists()
    assert filepath.is_file()

    with open(filepath, "r", encoding="utf-8") as f:
        assert json.load(f) == snapshot


# Verify that a second save completely replaces the previous snapshot.
def test_atomic_save_overwrites_existing_file(tmp_path):

    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    original = {
        "data": {"name": "Art"},
        "expires": {}
    }

    updated = {
        "data": {"name": "Vandelay"},
        "expires": {}
    } 

    persistence.save(original)

    assert persistence.load() == original

    persistence.save(updated)

    load_snapshot = persistence.load()

    assert load_snapshot == updated
    assert load_snapshot["data"]["name"] == "Vandelay"
    assert "city" not in load_snapshot

# Verify that repeated successful saves do not accumulate temporary files.
def test_atomic_save_no_temp_files_remaining(tmp_path):

    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    snapshot = {
        "data": {"name": "Art"},
        "expires": {}
    }

    for _ in range(5):
        persistence.save(snapshot)
        assert list(tmp_path.glob("*.tmp")) == []


    assert (tmp_path / "dump.json").exists()
    assert len(list(tmp_path.iterdir())) == 1

# Verify that a JSON serialisation failure does not corrupt an existing snapshot.
def test_save_serialization_failure(tmp_path):

    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    valid = {
        "data": {"name": "Art"},
        "expires": {}
    }

    invalid = {
        "data": {"name": "Art",
                 "numbers": {1, 2, 3}
                 },
        "expires": {}
    }

    persistence.save(valid)

    with pytest.raises(TypeError):
        persistence.save(invalid)

    assert persistence.load() == valid
    assert list(tmp_path.glob("*.tmp")) == []

# Verify that the original database survives a failure while synchronising the temporary file to disk.
def test_save_fsync_failure(tmp_path):
    
    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    original = {
        "data": {"name": "Art"},
        "expires": {}
    }

    updated = {
        "data": {"name": "Vandelay"},
        "expires": {}
    } 

    persistence.save(original)

    # Simulate replacement failure
    with patch(
        "mini_redis.persistence.os.fsync",
        side_effect=OSError("Disk synchronisation failed")
    ):
        with pytest.raises(OSError):
            persistence.save(updated)


        assert persistence.load() == original
        assert list(tmp_path.glob("*.tmp")) == []


# Verify that a failed first save leaves the directory clean, even when there is no previous snapshot.  
def test_save_cleans_up_temp_files_on_failure(tmp_path):

    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    original = {
        "data": {"name": "Art"},
        "expires": {}
    }

    assert not filepath.exists()

    # Simulate replacement failure
    with patch(
        "mini_redis.persistence.json.dump",
        side_effect=OSError("Disk full")
    ):
        with pytest.raises(OSError):
            persistence.save(original)

    assert list(tmp_path.glob("*.tmp")) == []


# Verify that the original exception reaches the calling code without being swallowed or replaced by another exception.
def test_save_propagates_exception(tmp_path):

    filepath = tmp_path / "dump.json"
    persistence = PersistenceManager(filepath)

    snapshot = {
        "data": {"name": "Art"},
        "expires": {}
    }

    error = PermissionError("Permission denied")

    with patch(
        "mini_redis.persistence.tempfile.NamedTemporaryFile",
        side_effect=error
    ):
        with pytest.raises(PermissionError) as exc_info:
            persistence.save(snapshot)


    assert exc_info.value is error
    assert str(exc_info.value) == "Permission denied"

    assert not filepath.exists()
    assert list(tmp_path.iterdir()) == []



# Exceptions testing
@pytest.mark.parametrize("snapshot", [
    None,
    [],
    "invalid",
    123,
    True,
    {},
    {"data": {}},
    {"expires": {}},
    {"data": [], "expires": {}},
    {"data": {}, "expires": []},
])
def test_restore_invalid_snapshot(db, snapshot):

    with pytest.raises(SnapshotError):
        db.restore(snapshot)


@pytest.mark.parametrize("snapshot", [
    {123: "Art"},
    {None: "Art"},
    {"name": 123},
    {"name": None},
    {"name": True},
    {"name": []},
    {"name": {}}  
])
def test_restore_invalid_data(db, snapshot):
    with pytest.raises(SnapshotError):
        db.restore(snapshot)



@pytest.mark.parametrize("expiry", [
    True,
    False,
    None,
    "tomorrow",
    [],
    {},
    float("nan"),
    float("inf"),
    float("-inf")
])
def test_restore_invalid_expiry(db, expiry):

    snapshot = {
        "data": {"name": "Art"},
        "expires": {"name": expiry}
    }

    with pytest.raises(SnapshotError):
        db.restore(snapshot)



def test_restore_orphaned_expiry(db):

    snapshot = {
        "data": {"name": "Art"},
        "expires": {"city": 1700000100.0}
    }

    with pytest.raises(SnapshotError):
        db.restore(snapshot)

def test_load_malformed_json(tmp_path):

    filepath = tmp_path / "dump.json"

    filepath.write_text('{"data":', encoding="utf-8")

    persistence = PersistenceManager(filepath)

    with pytest.raises(SnapshotError) as exc_info:
        persistence.load()

    assert isinstance(exc_info.value.__cause__, json.JSONDecodeError)


def test_load_empty_file(tmp_path):

    filepath = tmp_path / "dump.json"

    filepath.touch()

    persistence = PersistenceManager(filepath)

    with pytest.raises(SnapshotError):
        persistence.load()


def test_load_invalid_encoding(tmp_path):

    filepath = tmp_path / "dump.json"

    filepath.write_bytes(b"\xff\xfe\xfa")

    persistence = PersistenceManager(filepath)

    with pytest.raises(SnapshotError) as exc_info:
        persistence.load()

    assert isinstance(exc_info.value.__cause__, UnicodeDecodeError)


def test_load_permission_error(tmp_path):

    filepath = tmp_path / "dump.json"

    persistence = PersistenceManager(filepath)

    with patch(
        "pathlib.Path.open",
        side_effect=PermissionError("Permission denied")
    ):
        with pytest.raises(PermissionError) as exc_info:
            persistence.load()

def test_failed_restore_preserves_existing_data(db):

    db.set("name", "Art")
    db.set("city", "London")

    snapshot = {
        "data": {"name": "Vandelay"},
        "expires": {"name": "invalid"}
    }

    with pytest.raises(SnapshotError) as exc_info:
            db.restore(snapshot)

    assert db.get("name") == "Art"
    assert db.get("city") == "London"
    assert db.size() == 2
























    
    






















