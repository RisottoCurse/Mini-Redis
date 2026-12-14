class StorageEngine:

    # constructor
    def __init__(self) -> None:
        self._data: dict[str, str] = {}


    def set(self, key: str, value: str) -> None:
        self._data[key] = value


    def get(self, key: str) -> str | None:
        if key in self._data:
            return self._data[key]

        return None
    

    def delete(self, key: str) -> int:
        if key in self._data:
            del self._data[key]
            return 1
        
        return 0


    def exists(self, key: str) -> bool:
        return key in self._data
            
    
    def keys(self) -> list[str]:
        return list(self._data.keys())


    def clear(self) -> None:
        self._data.clear()


    def size(self) -> int:
        return len(self._data)