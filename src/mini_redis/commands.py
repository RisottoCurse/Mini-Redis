import shlex 

from mini_redis.storage import StorageEngine
from mini_redis.persistence import PersistenceManager
from mini_redis.exceptions import SnapshotError

class Status(str):
    pass

class CommandError(str):
    pass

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
        "LOAD": (0,),
        "INCR": (1,)
    }


    def __init__(self, storage: StorageEngine, persistence: PersistenceManager) -> None:

        self._storage = storage
        self._persistence = persistence


    def execute(self, raw_command: str) -> str | int | list[str]:


        try:
            parts = shlex.split(raw_command)
        except ValueError as e:
            return (f"ERR {e}")
            

        if not parts:
            return ("ERR Empty input")
            

        command = parts[0].upper()
        args    = parts[1:]

        if command not in self.COMMAND_ARGS:
            return CommandError("ERR command not found")
            

        if len(args) not in self.COMMAND_ARGS[command]:
            return CommandError(f"ERR wrong number of arguments for {command}")
            

        elif command == "PING":
            return Status("PONG")

        elif command == "SET":

            if len(args) == 2:
                self._storage.set(*args)
                return Status("OK")
            
            if args[2].upper() != "EX":
                return CommandError("ERR Syntax Error")


            try:
                seconds = int(args[3])
                if seconds <= 0:
                    return CommandError("Expiration time must be greater than 0")
                    
            except ValueError as e:
                return CommandError(f"ERR {e}")
                

            # pass it into expire function
            self._storage.set(args[0], args[1], seconds=seconds)
            return Status("OK")

        
        elif command == "GET":
            return self._storage.get(*args)
        

        elif command == "DEL":
            return int((self._storage.delete(*args)))


        elif command == "EXISTS":
            return int(self._storage.exists(*args))


        elif command == "KEYS":
            return list((self._storage.keys()))
    

        elif command == "FLUSHALL":
            self._storage.clear()
            return Status("OK")


        elif command == "DBSIZE":
            return (self._storage.size())

        elif command == "TTL":
            return (self._storage.ttl(*args))

        elif command == "EXPIRE":
            try:
                seconds = int(args[1])
            except ValueError as e:
                return CommandError(f"ERR {e}")
                
            return int(self._storage.expire(args[0], seconds))

        elif command == "SAVE":

            try:
                snapshot = self._storage.snapshot()
                self._persistence.save(snapshot)
                return Status("OK")

            except SnapshotError as e:
                return CommandError(f"ERR {e}")

            except OSError as e:
                return CommandError(f"ERR {e}")

        elif command == "LOAD":

            try:
                snapshot = self._persistence.load()
                self._storage.restore(snapshot)
                return Status("OK")
            
            except FileNotFoundError:
                return CommandError("ERR No snapshot file found")

            except (SnapshotError, OSError) as e:
                return CommandError(f"ERR {e}")
            
        if command == "INCR":
            
            try:
                return self._storage.increment(*args)

            except ValueError:
                return CommandError("ERR value is not an integer or out of range")

            
                
                







        