import shlex 

from mini_redis.storage import StorageEngine
from mini_redis.persistence import PersistenceManager
from mini_redis.exceptions import SnapshotError

class CommandProcessor:

    COMMAND_ARGS = {
        "PING": (0,),
        "SET": (2, 4),
        "GET": (1,),
        "DEL": (1,),
        "EXISTS": (1,),
        "KEYS": (0,),
        "FLUSHALL": (0,),
        "DBSIZE": (0,),
        "EXPIRE": (2,),
        "TTL": (1,),
        "SAVE": (0,),
        "LOAD": (0,)
    }


    def __init__(self, storage: StorageEngine, persistence: PersistenceManager) -> None:

        self._storage = storage
        self._persistence = persistence


    def execute(self, raw_command: str) -> str:


        try:
            parts = shlex.split(raw_command)
        except ValueError as e:
            return (f"ERR {e}")
            

        if not parts:
            return ("ERR Empty input")
            

        command = parts[0].upper()
        args    = parts[1:]

        if command not in self.COMMAND_ARGS:
            return "ERR command not found"
            

        if len(args) not in self.COMMAND_ARGS[command]:
            return (f"ERR wrong number of arguments for {command}")
            

        elif command == "PING":
            return "PONG"

        elif command == "SET":

            if len(args) == 2:
                self._storage.set(*args)
                return "OK"
            
            if args[2].upper() != "EX":
                return "ERR Syntax Error"


            try:
                seconds = int(args[3])
                if seconds <= 0:
                    return ("Expiration time must be greater than 0")
                    
            except ValueError as e:
                return (f"ERR {e}")
                

            # pass it into expire function
            self._storage.set(args[0], args[1], seconds=seconds)
            return "OK"

        
        elif command == "GET":
            value = self._storage.get(*args)
            if value is None:
                return "(nil)"
            else:
                return (f'"{value}"')
        

        elif command == "DEL":
            return str((self._storage.delete(*args)))


        elif command == "EXISTS":
            return str((int(self._storage.exists(*args))))       


        elif command == "KEYS":
            return str((self._storage.keys()))
    

        elif command == "FLUSHALL":
            self._storage.clear()
            return "OK"


        elif command == "DBSIZE":
            return str((self._storage.size()))

        elif command == "TTL":
            return str((self._storage.ttl(*args)))

        elif command == "EXPIRE":
            try:
                seconds = int(args[1])
            except ValueError as e:
                return (f"ERR {e}")
                
            return str((int(self._storage.expire(args[0], seconds))))

        elif command == "SAVE":

            try:
                snapshot = self._storage.snapshot()
                self._persistence.save(snapshot)
                return "OK"

            except SnapshotError as e:
                return (f"ERR {e}")

            except OSError as e:
                return (f"ERR {e}")

        elif command == "LOAD":

            try:
                snapshot = self._persistence.load()
                self._storage.restore(snapshot)
                return "OK"
            
            except FileNotFoundError:
                return "ERR No snapshot file found"

            except (SnapshotError, OSError) as e:
                return (f"ERR {e}")





        