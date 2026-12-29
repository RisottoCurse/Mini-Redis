from mini_redis.storage import StorageEngine
from unittest.mock import patch
from mini_redis.persistence import PersistenceManager


def test_save_load_restore(tmp_path):
    filepath = tmp_path / "dump.json"

    # Create original database
    db = StorageEngine()
    db.set("name", "Art")
    db.set("city", "London")

    # Save to disk
    persistence = PersistenceManager(filepath)
    persistence.save(db.snapshot())

    # Simulate restarting the application
    new_db = StorageEngine()

    # Load and restore
    snapshot = persistence.load()
    new_db.restore(snapshot)

    # Verify restored state
    assert new_db.get("name") == "Art"
    assert new_db.get("city") == "London"
    assert new_db.size() == 2