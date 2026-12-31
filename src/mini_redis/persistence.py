import json 
import os
import tempfile

from pathlib import Path
from mini_redis.exceptions import SnapshotError
from mini_redis.storage import StorageEngine


# Serializing JSON converts an in-memory object or data structure into a JSON string (or byte stream) for storage or transmission, 
# while deserializing JSON does the reverse, turning that JSON back into a usable object in your program

class PersistenceManager:

    def __init__(self, filepath: str | Path):

        self._filepath = Path(filepath)

    def save(self, snapshot: dict) -> None:

        self._filepath.parent.mkdir(parents=True, exist_ok=True)

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._filepath.parent,
                suffix=".tmp",
                delete=False
            ) as f:
                # Store temporary file path
                temp_path = Path(f.name)

                # Serialise snapshot
                json.dump(snapshot, f, indent=4)

                # Flush Python's internal buffer
                f.flush()

                # Synchronise file to disk
                os.fsync(f.fileno())

            # Atomically replace the original snapshot
            os.replace(temp_path, self._filepath)
            
        except Exception:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
            raise
            
        

    def load(self) -> dict:

        try:
            with self._filepath.open("r", encoding="utf-8") as f:
                return json.load(f)
            
        except json.JSONDecodeError as e:
            raise SnapshotError(f"Invalid JSON at line {e.lineno}, column {e.colno}") from e
        
        except UnicodeDecodeError as e:
            raise SnapshotError("Invalid UTF-8 encoding") from e
        
        
    def load_on_startup(self, db: StorageEngine,) -> bool:

        try:
            snapshot = self.load()
            db.restore(snapshot)

            print("Database loaded from disk.")
            return True

        except FileNotFoundError:
            return True

        except (SnapshotError, OSError) as e:
            print(f"WARNING: {e}")
            return False
        
    def save_on_shutdown(self, db: StorageEngine) -> None:

        try:
            snapshot = db.snapshot()
            self.save(snapshot)

            print("Database saved to disk.")

        except (SnapshotError, OSError) as e:
            print(f"WARNING: Failed to save database: {e}")
            

                                







    


        

        


