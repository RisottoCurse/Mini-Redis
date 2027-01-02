import math
import time
import threading 

from mini_redis.exceptions import SnapshotError



class StorageEngine:

    # constructor
    def __init__(self) -> None:
        self._data: dict[str, str] = {}
        self._expires: dict[str, float] = {} # We store the time at which a key expires, not the number of seconds remaining.
        self._lock = threading.RLock()


    def set(self, key: str, value: str, seconds: int | None = None) -> None:

        if seconds is not None and seconds <= 0:
            raise ValueError("Expiration time must be greater than zero")

        with self._lock:
                self._data[key] = value
                if seconds is not None:
                    self._expires[key] = time.monotonic() + seconds
                else:
                    self._expires.pop(key, None)


    def get(self, key: str) -> str | None:
        with self._lock:
            self._purge_if_expired(key)
            return self._data.get(key)
    

    def delete(self, key: str) -> int:
        with self._lock:
            self._purge_if_expired(key)
            if key in self._data:
                del self._data[key]
                self._expires.pop(key, None)
                return 1
            
            return 0

    def exists(self, key: str) -> bool:
        with self._lock:
            self._purge_if_expired(key)
            return key in self._data
            
    
    def keys(self) -> list[str]:
        with self._lock:
            self._purge_all_expired()
            return list(self._data.keys())


    def clear(self) -> None:
        with self._lock:
            self._data.clear()
            self._expires.clear()


    def size(self) -> int:
        with self._lock:
            self._purge_all_expired()
            return len(self._data)

    
    def expire(self, key: str, seconds: int) -> bool:
        with self._lock:
            self._purge_if_expired(key)

            if key not in self._data:
                return False
            
            if seconds <= 0:
                self.delete(key)
                return True
            
            self._expires[key] = time.monotonic() + seconds
            return True
        
        
    def ttl(self, key: str) -> int:
        with self._lock:
            self._purge_if_expired(key)

            # key does not exist or has expired
            if key not in self._data:
                return -2
            
            # key exists but has no expiration date
            if key not in self._expires:
                return -1
            
            remaining = self._expires[key] - time.monotonic()

            if remaining <= 0:
                self._data.pop(key, None)
                self.expire.pop(key, None)
                return -2

            return int(remaining)
        
    # public function to remove expired keys
    def purge_expired(self) -> None:
        with self._lock:
            self._purge_all_expired()

    # Returns an independent snapshot of the current database state.
    def snapshot(self) -> dict:
        with self._lock: 
            self._purge_all_expired()

            mono_now = time.monotonic()
            unix_now = time.time()

            expires = {}

            for key, expiry in self._expires.items():
                remaining_ttl = expiry - mono_now
                unix_expiry = remaining_ttl + unix_now
                expires[key] = unix_expiry

            return {
                "data": self._data.copy(),
                "expires": expires
            }
        
    def restore(self, snapshot: dict) -> None:

        self._validate_snapshot(snapshot)
        
        with self._lock:
        
            mono_now = time.monotonic()
            unix_now = time.time()

            data = snapshot["data"].copy()
            expires = {}

            for key, expiry in snapshot["expires"].items():
                
                # Calculate remaining lifetime
                remaining = expiry - unix_now

                # Discard keys that expired during downtime                
                if remaining <= 0:
                    data.pop(key, None)
                    continue

                # Convert Unix timestamp to monotonic timestamp
                mono_expiry = mono_now + remaining
                expires[key] = mono_expiry

            self._expires = expires
            self._data = data

        
    def increment(self, key: str) -> int:

        with self._lock:

            self._purge_if_expired(key)
            
            # python int() automatically raises ValueError
            value = int(self._data.get(key, "0"))
            
            value += 1
            self._data[key] = str(value)
            return value


    def _is_expired(self, key: str) -> bool:
        if key not in self._expires:
            return False

        return time.monotonic() >= self._expires[key]
    

    def _purge_if_expired(self, key: str) -> bool:
        if self._is_expired(key):
            self._data.pop(key, None)
            self._expires.pop(key, None)
            return True
        return False
    
    def _purge_all_expired(self) -> None:
        for key in list(self._expires):
            self._purge_if_expired(key)


    # Exceptions
    @staticmethod
    def _validate_snapshot(snapshot: dict) -> None:

        if not isinstance(snapshot, dict):
            raise SnapshotError("Snapshot must be dictionary")
        
        data = snapshot.get("data")
        expires = snapshot.get("expires")
        
        if not isinstance(data, dict):
            raise SnapshotError("Invalid or missing 'data' field")
        
        if not isinstance(expires, dict):
            raise SnapshotError("Invalid or missing 'expires' field")
        
        # Validate stored keys and values
        for key, value in snapshot["data"].items():

            if not isinstance(key, str):
                raise SnapshotError(
                    f"Invalid key type. "
                    f"Expected str, received {type(key).__name__}"
                )
            
            if not isinstance(value, str):
                raise SnapshotError(
                    f"Invalid value for value '{key}'. "
                    f"Expected str, received {type(value).__name__}"
                )
            
        # Validate expiration timestamps
        for key, expiry in snapshot["expires"].items():

            if not isinstance(key, str):
                raise SnapshotError("Expiration key must be a string")
            
            if key not in snapshot["data"]:
                raise SnapshotError(f"{key} not present in snapshot")
            
            if isinstance(expiry, bool):
                raise SnapshotError(f"Boolean expiration for key: '{key}'")

            if not isinstance(expiry, (int, float)):
                raise SnapshotError(f"Invalid expiration type for key '{key}'")
            
            if not math.isfinite(expiry):
                raise SnapshotError(f"Invalid timestamp for: {key}, must be finite")
            

        




