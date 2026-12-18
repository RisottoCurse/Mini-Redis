from mini_redis.storage import StorageEngine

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
        parts = user_input.split()

        if not parts:
            continue

        command = parts[0].upper()
        args    = parts[1:]

        if command not in command_args:
            print("ERR command not found")
            continue

        args_len = command_args[command] 

        if command == "EXIT":
            print("Goodbye!")
            break
        
        elif command == "PING":
            if len(args) > 0:
                print("ERR wrong number of arguments for PING")
                continue
            
            print("PONG")

        elif command == "SET":
            if len(args) != args_len:
                print("ERR wrong number of arguments for SET")
                continue

            db.set(*args)
            print("OK")
        
        elif command == "GET":
            if len(args) != args_len:
                print("ERR wrong number of arguments for GET")
                continue

            value = db.get(*args)
            if value is None:
                print("(nil)")
            else:
                print(f'"{value}"')
        

        elif command == "DEL":
            print(db.delete(*args))


        elif command == "EXISTS":
            if len(args) != args_len:
                print("ERR wrong number of arguments for EXISTS")
                continue

            print(int(db.exists(*args)))         


        elif command == "KEYS":
            print(db.keys())
    

        elif command == "FLUSHALL":
            db.clear()
            print("OK")


        elif command == "DBSIZE":
            print(db.size())
        
        else:
            print("ERR unknown command")
        
if __name__ == "__main__":
    main()

