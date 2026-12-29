from pathlib import Path

from mini_redis.storage import StorageEngine 
from mini_redis.expiration import  ExpirationWorker
from mini_redis.persistence import PersistenceManager
from mini_redis.exceptions import SnapshotError

import shlex

def main() -> None:

    db = StorageEngine()

    worker = ExpirationWorker(db, interval=10)
    persistence = PersistenceManager(Path("data/dump.json"))

    print("Mini-Redis v0.1.0")

    auto_save = load_on_startup(db, persistence)

    worker.start()

    try:
        run_cli(db, persistence)

    except (KeyboardInterrupt, EOFError):
        print("\nShutting down Mini-Redis...")

    finally:
        worker.stop()

    if auto_save:
        save_on_shutdown(db, persistence)
    else:
        print("WARNING: Automatic saving disabled")
        
    print("Goodbye!")



def load_on_startup(db: StorageEngine, persistence: PersistenceManager) -> bool:

    try:

        snapshot = persistence.load()

        db.restore(snapshot)

        print("Database loaded from disk.")
        return True

    except FileNotFoundError:
        return True

    except (SnapshotError, OSError) as e:
        print(f"WARNING: {e}")
        return False
    
def save_on_shutdown(db: StorageEngine, persistence: PersistenceManager) -> None:

    try:
        snapshot = db.snapshot()
        persistence.save(snapshot)

        print("Database saved to disk.")

    except (SnapshotError, OSError) as e:
        print(f"WARNING: Failed to save database: {e}")

def run_cli(db: StorageEngine, persistence: PersistenceManager) -> None:

    command_args = {
        "EXIT": (0,),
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

    try:

        while True:

            user_input = input("mini-redis> ")
            
            try:
                parts = shlex.split(user_input)
            except ValueError as e:
                print(f"ERR {e}")
                continue


            if not parts:
                continue

            command = parts[0].upper()
            args    = parts[1:]

            if command not in command_args:
                print("ERR command not found")
                continue

            if len(args) not in command_args[command]:
                print(f"ERR wrong number of arguments for {command}")
                continue


            if command == "EXIT":
                break
            
            elif command == "PING":
                print("PONG")

            elif command == "SET":

                if len(args) == 2:
                    db.set(*args)
                    print("OK")

                elif len(args) == 4:
                    if args[2].upper() != "EX":
                        print("ERR Syntax Error")
                        continue
                    
                    try:
                        seconds = int(args[3])
                        if seconds <= 0:
                            print("Expiration time must be greater than 0")
                            continue
                    except ValueError as e:
                        print(f"ERR {e}")
                        continue

                    # pass it into expire function
                    db.set(args[0], args[1], seconds=seconds)
                    print("OK")

            
            elif command == "GET":
                value = db.get(*args)
                if value is None:
                    print("(nil)")
                else:
                    print(f'"{value}"')
            

            elif command == "DEL":
                print(db.delete(*args))


            elif command == "EXISTS":
                print(int(db.exists(*args)))         


            elif command == "KEYS":
                print(db.keys())
        

            elif command == "FLUSHALL":
                db.clear()
                print("OK")


            elif command == "DBSIZE":
                print(db.size())

            elif command == "TTL":
                print(db.ttl(*args))

            elif command == "EXPIRE":
                try:
                    key = args[0]
                    seconds = int(args[1])
                except ValueError as e:
                    print(f"ERR {e}")
                    continue
                
                print(int(db.expire(key, seconds)))

            elif command == "SAVE":

                try:
                    snapshot = db.snapshot()
                    persistence.save(snapshot)
                    print("OK")

                except SnapshotError as e:
                    print(f"ERR {e}")

                except OSError as e:
                    print(f"ERR {e}")

            elif command == "LOAD":

                try:
                    snapshot = persistence.load()
                    db.restore(snapshot)
                    print("OK")

                except SnapshotError as e:
                    print(f"ERR {e}")

                except FileNotFoundError:
                    print("ERR No snapshot file found")

                except OSError as e:
                    print(f"ERR {e}")

    except KeyboardInterrupt:
        print("Keyboard interrupt received")

    except EOFError:
        print("End of input received")

    finally:
        print("Cleaning up resources")




if __name__ == "__main__":
    main()

