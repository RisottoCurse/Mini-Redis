import json 
import os
import tempfile

from pathlib import Path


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
            contents = self._filepath.read_text(encoding="utf-8")
            return json.loads(contents)

        except FileNotFoundError:
            return {
                "data": {},
                "expires": {}
            }
        
        except json.JSONDecodeError as e:
            raise ValueError("Corrupted database snapshot") from e
                            







    


        

        


