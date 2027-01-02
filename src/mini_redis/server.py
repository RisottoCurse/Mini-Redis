import socket
import shlex
import threading
from pathlib import Path

from mini_redis.storage import StorageEngine
from mini_redis.persistence import PersistenceManager
from mini_redis.expiration import ExpirationWorker

from mini_redis.commands import (
    CommandProcessor,
    Status,
    CommandError,
)

from mini_redis.protocol import (
    encode_simple_string,
    encode_error,
    encode_integer,
    encode_bulk_string,
    encode_array,
    decode_resp,
    RESPError,
)


HOST = "127.0.0.1"
PORT = 6379
ADDR = (HOST, PORT)



def encode_response(response) -> bytes:

    if isinstance(response, CommandError):
        message = response.replace("\r", " ").replace("\n", " ")
        return encode_error(message)

    if isinstance(response, Status):
        return encode_simple_string(response)

    if isinstance(response, int):
        return encode_integer(int(response))

    if isinstance(response, list):
        return encode_array(response)

    if isinstance(response, str) or response is None:
        return encode_bulk_string(response)

    raise TypeError("Unsupported response type")


# Receives multiple commands from the connected client
def handle_client(connection: socket.socket, processor: CommandProcessor) -> None:

    # Receive commands until the client disconnects
    with connection.makefile("rb") as reader:

        # while we are connected
        while True:
            try:
                parts = decode_resp(reader)
            except EOFError:
                break
            except (ValueError, RESPError):
                connection.sendall(encode_error("ERR Invalid RESP message"))
                break

            if (
                not isinstance(parts, list)
                or not parts
                or not all(isinstance(part, str) for part in parts)
            ):
                connection.sendall(
                    encode_error("ERR Invalid command")
                )
                continue

            raw_command = shlex.join(parts)

            response = processor.execute(raw_command)

            connection.sendall(encode_response(response))

def client_worker(connection: socket.socket, address: tuple[str, int], processor: CommandProcessor) -> None:

    with connection:
        try:
            handle_client(connection, processor)

        except (ConnectionResetError, BrokenPipeError):
            print(f"Client connection lost: {address}")

        finally:
            print(f"Client disconnected: {address}")


# Accepts new clients
def start_server() -> None:

    db = StorageEngine()
    persistence = PersistenceManager(Path("data/server_dump.json"))
    processor = CommandProcessor(db, persistence)
    worker = ExpirationWorker(db)


    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

        # Allow reuse of recently closed socket addresses
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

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

                thread = threading.Thread(
                    target=client_worker, 
                    args=(connection, address, processor),
                    name=f"Client-{address[0]}:{address[1]}",
                    daemon=True
                )

                thread.start()

                print(f"Active threads: {threading.active_count()}")

                for active_thread in threading.enumerate():
                    print(f"  - {active_thread.name}")
        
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