import socket

HOST = "127.0.0.1"
PORT = 6379
ADDR = (HOST, PORT)

# Receives multiple commands from the connected client
def handle_client(connection: socket.socket) -> None:

    # Receive commands until the client disconnects
    with connection.makefile("rb") as reader:
        for line in reader:
            command = line.decode("utf-8").strip().upper()

            # Respond to PING with PONG 
            # Respond to unknown commands with an error
            if command == "PING":
                connection.sendall(b"PONG\r\n")
            else:
                connection.sendall((b"ERR unknown command\r\n"))


# Accepts new clients
def start_server() -> None:

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

        # Bind the socket (requires a tuple)
        server.bind(ADDR)

        # Listen for connections
        server.listen()

        # Print server address
        print(f"Mini-Redis listening on {HOST}:{PORT}")
        print(f"server: {server}")

        while True:

            # Accept a connection (connection = a new socket used to communicate with clients, add = the client IP and port num)
            connection, address = server.accept()

            # Print client address
            print(f"Client connected on addres: {address}")

            # Handle the client using a context manager
            with connection:
                handle_client(connection)
            
            print(f"Client disconnected: {address}")


if __name__ == "__main__":
    start_server()