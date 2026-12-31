import socket
from pathlib import Path

from mini_redis.storage import StorageEngine
from mini_redis.persistence import PersistenceManager
from mini_redis.expiration import ExpirationWorker
from mini_redis.commands import CommandProcessor
from mini_redis.exceptions import SnapshotError

HOST = "127.0.0.1"
PORT = 6379
ADDR = (HOST, PORT)

# Receives multiple commands from the connected client
def handle_client(connection: socket.socket, processor: CommandProcessor) -> None:

    # Receive commands until the client disconnects
    with connection.makefile("rb") as reader:

        for line in reader:

            command = line.decode("utf-8").rstrip('\r\n')

            response = processor.execute(command)

            connection.sendall(
                f"{response}\r\n".encode("utf-8")
            )



# Accepts new clients
def start_server() -> None:

    db = StorageEngine()
    persistence = PersistenceManager(Path("data/server_dump.json"))
    processor = CommandProcessor(db, persistence)
    worker = ExpirationWorker(db)


    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

        # Bind the socket (requires a tuple)
        server.bind(ADDR)

        # Listen for connections
        server.listen()

        # Print server address
        print(f"Mini-Redis listening on {HOST}:{PORT}")
        print(f"server: {server}")

        # Restore db
        auto_save = persistence.load_on_startup(db)

        worker.start()

        try:
            while True:

                # Accept a connection (connection = a new socket used to communicate with clients, add = the client IP and port num)
                connection, address = server.accept()

                # Print client address
                print(f"Client connected on addres: {address}")

                # Handle the client using a context manager
                with connection:
                    try:
                        handle_client(connection, processor)
                    except (ConnectionResetError, BrokenPipeError):
                        print("Client connection lost")
                
                print(f"Client disconnected: {address}")
        
        except KeyboardInterrupt:
            print("\nShutting down Mini-Redis")

        finally:
            worker.stop() 

        # save db
        if auto_save:
            persistence.save_on_shutdown(db)
        else:
            print("WARNING: Automatic saving disabled")

        print("Goodbye!")

if __name__ == "__main__":
    start_server()