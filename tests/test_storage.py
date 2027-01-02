import pytest
from unittest.mock import patch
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

def test_increment_missing_key(db):

    result = db.increment("counter")

    assert result == 1
    assert db.get("counter") == "1"


def test_increment_existing_key(db):

    db.set("counter", "10")

    result = db.increment("counter")

    assert result == 11
    assert db.get("counter") == "11"


def test_increment_multiple_times(db):

    for i in range(1, 101):
        assert db.increment("counter") == i

    assert db.get("counter") == "100"


def test_increment_zero(db):

    db.set("counter", "0")

    assert db.increment("counter") == 1
    assert db.get("counter") == "1"


def test_increment_negative_value(db):

    db.set("counter", "-5")

    assert db.increment("counter") == -4
    assert db.get("counter") == "-4"

@pytest.mark.parametrize("value", [
    "Art",
    "Vandelay",
    "3.14",
    "-2.5",
    "",
    " ",
    "123abc",
    "True",
    "None",
    "1e5",
])
def test_increment_invalid_value(db, value):

    db.set("counter", value)

    with pytest.raises(ValueError):
        db.increment("counter")

    assert db.get("counter") == value


def test_increment_return_type(db):

    result = db.increment("counter")

    assert type(result) is int


def test_increment_storage_type(db):

    db.increment("counter")

    assert type(db.get("counter")) is str

def test_increment_preserves_expiration(db):

    with patch("mini_redis.storage.time.monotonic", return_value=1000.0):

        db.set("counter", "10")
        db.expire("counter", 100)

        assert db.ttl("counter") == 100

    with patch("mini_redis.storage.time.monotonic", return_value=1030.0):

        assert db.increment("counter") == 11

        assert db.ttl("counter") == 70
        assert db.get("counter") == "11"


def test_increment_expired_key(db):

    with patch("mini_redis.storage.time.monotonic", return_value=1000.0):

        db.set("counter", "10")
        db.expire("counter", 10)

    with patch("mini_redis.storage.time.monotonic", return_value=1020.0):

        assert db.increment("counter") == 1

        assert db.get("counter") == "1"
        assert db.ttl("counter") == -1


def test_increment_permanent_key(db):

    db.set("counter", "10")

    db.increment("counter")

    assert db.ttl("counter") == -1

def test_increment_does_not_affect_other_keys(db):

    db.set("name", "Art")
    db.set("counter", "10")

    db.increment("counter")

    assert db.get("name") == "Art"
    assert db.get("counter") == "11"


def test_increment_missing_key_increases_dbsize(db):

    assert db.size() == 0

    db.increment("counter")

    assert db.size() == 1


def test_increment_existing_key_preserves_dbsize(db):

    db.set("counter", "10")

    assert db.size() == 1

    db.increment("counter")

    assert db.size() == 1

def test_increment_crosses_zero(db):

    db.set("counter", "-1")

    assert db.increment("counter") == 0
    assert db.get("counter") == "0"


def test_increment_large_integer(db):

    db.set("counter", "9223372036854775806")

    assert db.increment("counter") == 9223372036854775807
    assert db.get("counter") == "9223372036854775807"