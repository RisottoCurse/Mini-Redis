from pathlib import Path

from mini_redis.storage import StorageEngine 
from mini_redis.expiration import  ExpirationWorker
from mini_redis.persistence import PersistenceManager
from mini_redis.commands import (
    CommandProcessor,
    Status,
    CommandError,
)

def main() -> None:

    db = StorageEngine()
    worker = ExpirationWorker(db, interval=10)
    persistence = PersistenceManager(Path("data/dump.json"))

    print("Mini-Redis v0.1.0")

    auto_save = persistence.load_on_startup(db)

    worker.start()

    try:
        run_cli(db, persistence)

    except (KeyboardInterrupt, EOFError):
        print("\nShutting down Mini-Redis...")

    finally:
        worker.stop()

    if auto_save:
        persistence.save_on_shutdown(db)
    else:
        print("WARNING: Automatic saving disabled")
        
    print("Goodbye!")


def run_cli(db: StorageEngine, persistence: PersistenceManager) -> None:
        
        processor = CommandProcessor(db, persistence)

        while True:

            raw_command = input("mini-redis> ").strip()

            if not raw_command:
                continue

            if raw_command.upper() == "EXIT":
                break

            response = processor.execute(raw_command)

            if response is None:
                print("(nil)")

            elif isinstance(response, (Status, CommandError)):
                print(response)
            
            elif isinstance(response, str):
                print(f'"{response}"')
            
            else:
                print(response)


if __name__ == "__main__":
    main()


