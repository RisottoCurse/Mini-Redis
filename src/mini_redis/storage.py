import time

class StorageEngine:

    # constructor
    def __init__(self) -> None:
        self._data: dict[str, str] = {}
        self._expires: dict[str, float] = {} # We store the time at which a key expires, not the number of seconds remaining.


    def set(self, key: str, value: str) -> None:
        self._data[key] = value
        self._expires.pop(key, None)


    def get(self, key: str) -> str | None:
        self._purge_if_expired(key)
        if key in self._data:
            return self._data[key]

        return None
    

    def delete(self, key: str) -> int:
        self._purge_if_expired(key)
        if key in self._data:
            del self._data[key]
            self._expires.pop(key, None)
            return 1
        
        return 0


    def exists(self, key: str) -> bool:
        self._purge_if_expired(key)
        return key in self._data
            
    
    def keys(self) -> list[str]:
        self._purge_all_expired()
        return list(self._data.keys())


    def clear(self) -> None:
        self._data.clear()
        self._expires.clear()


    def size(self) -> int:
        self._purge_all_expired()
        return len(self._data)

    
    def expire(self, key: str, seconds: int) -> bool:
        self._purge_if_expired(key)

        if key not in self._data:
            return False
        
        if seconds <= 0:
            self.delete(key)
            return True
        
        self._expires[key] = time.monotonic() + seconds
        return True

    def _is_expired(self, key: str) -> bool:
        if key not in self._expires:
            return False

        return time.monotonic() >= self._expires[key]
    

    def _purge_if_expired(self, key: str) -> bool:
        if self._is_expired(key):
            self._data.pop(key, None)
            self._expires.pop(key, None)
            return True
        else:
            return False
    
    def _purge_all_expired(self):
        for key in list(self._expires):
            self._purge_if_expired(key)

    def ttl(self, key: str) -> int:
        
        int(self._purge_if_expired(key))

        # key does not exist or has expired
        if key not in self._data:
            return -2
        
        # key exists but has no expiration date
        if key not in self._expires:
            return -1

        return int(self._expires[key] - time.monotonic())


        
            

        


