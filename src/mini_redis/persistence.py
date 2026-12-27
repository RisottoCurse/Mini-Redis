import json 
from pathlib import Path

# Serializing JSON converts an in-memory object or data structure into a JSON string (or byte stream) for storage or transmission, 
# while deserializing JSON does the reverse—turning that JSON back into a usable object in your program

class PersistenceManager:

    def __init__(self, filepath: str | Path):

        self._filepath = Path(filepath)

    def save(self, snapshot: dict) -> None:

        self._filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with self._filepath.open("w", encoding="utf-8") as f:
            json.dump(snapshot, f, indent=4)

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
                            







    


        

        


