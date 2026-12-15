import pytest
from mini_redis.storage import StorageEngine


@pytest.fixture
def db() -> StorageEngine:
    return StorageEngine()


def test_empty_database(db):
    assert db.size() == 0

def test_set_and_get(db):
    db.set("name","Art")
    assert db.get("name") == "Art"

def test_get_missing_key(db):
    assert db.get("name") is None

def test_overwrite_key(db):
    db.set("name", "Alice")
    db.set("name", "Art")
    assert db.get("name") == "Art"
    assert db.size() == 1

def test_delete_existing_key(db):
    db.set("name", "Art")
    assert db.delete("name") == 1
    assert db.size() == 0

def test_delete_missing_key(db):
    db.set("name", "Art")
    assert db.delete("age") == 0

def test_exists(db):
    db.set("name", "Art")
    assert db.exists("name") is True

def test_exists_missing_key(db):
    db.set("name", "Art")
    assert db.exists("age") is False

def test_keys(db):
    db.set("name", "Art")
    db.set("surname", "Vandelay")
    db.set("job", "Architect")
    assert set(db.keys()) == {"name", "surname", "job"}

def test_clear(db):
    db.set("name", "Art")
    db.set("surname", "Vandelay")
    db.set("job", "Architect")
    db.clear()
    assert db.keys() == []
    
def test_size(db):
    assert db.size() == 0
    db.set("name", "Art")
    assert db.size() == 1
    db.set("surname", "Vandelay")
    assert db.size() == 2
    db.set("job", "Architect")
    assert db.size() == 3
    db.delete("job")
    assert db.size() == 2
    db.clear()
    assert db.size() == 0

def test_empty_string_value(db):
    db.set("name","")
    assert db.get("name") == ""

def test_instance_independence():
    db1 = StorageEngine()
    db2 = StorageEngine()

    db1.set("name", "Art")
    db2.set("age", "25")

    assert db1.get("age")   == None
    assert db2.get("name")  == None    



