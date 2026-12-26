import json 
from pathlib import Path

class PersistenceManager:

    def __init__(self, filepath: str | Path):

        self._filepath = Path(filepath)

    def save(self, snapshot: dict) -> None:

        self._filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with self._filepath.open("w", encoding="utf-8") as f:
            json.dump(snapshot, f, indent=4)


        

        


