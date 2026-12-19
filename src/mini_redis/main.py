from mini_redis.storage import StorageEngine
import shlex

def main() -> None:

    db = StorageEngine()

    print("Mini-Redis v0.1.0")

    command_args = {
        "EXIT": 0,
        "PING": 0,
        "SET": 2,
        "GET": 1,
        "DEL": 1,
        "EXISTS": 1,
        "KEYS": 0,
        "FLUSHALL": 0,
        "DBSIZE": 0
    }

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

        if len(args) != command_args[command]:
            print(f"ERR wrong number of arguments for {command}")
            continue
        

        if command == "EXIT":
            print("Goodbye!")
            break
        
        elif command == "PING":
            print("PONG")

        elif command == "SET":
            db.set(*args)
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
        
if __name__ == "__main__":
    main()

