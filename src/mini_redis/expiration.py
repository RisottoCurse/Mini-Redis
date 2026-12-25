import threading
from mini_redis.storage import StorageEngine

class ExpirationWorker:

    #constuctor
    def __init__(self, storage: StorageEngine, interval: float=1.0) -> None:

        # Store the expiration check interval
        if interval <= 0:
            raise ValueError("Interval must be greater than zero")
        
        self._interval = interval
        self._storage = storage

        self._stop_event = threading.Event() # initially False

        # create the background thread
        self._worker = threading.Thread(target=self._run, daemon=False, name="ExpirationWorker")
        

    def start(self) -> None:
        self._worker.start()

    def stop(self) -> None:
        self._stop_event.set()
        self._worker.join()


    def _run(self) -> None:
        while not self._stop_event.is_set(): # runs when _stop_event is False
            self._storage.purge_expired()
            self._stop_event.wait(timeout=self._interval)
            