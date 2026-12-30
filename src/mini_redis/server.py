import socket

HOST = "127.0.0.1"
PORT = 6379

def handle_client(connection: socket.socket) -> None:

    # Receive commands until the client disconnects
    with connection.makefile("rb") as reader:
        for line in reader:
            command = line.decode("utf-8").strip().upper()
        
        data = connection.recv(1024)

    # Respond to PING with PONG
    if data.decode() == "PING":
        connection.sendall("PONG\r\n".encode("utf-8"))
    
    # Respond to unknown commands with an error
    if data.decode() not in 

    pass


def start_server() -> None:

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

        # Bind the socket (requires a tuple)
        server.bind((HOST, PORT))

        # Listen for connections
        server.listen()

        # Print server address
        print(server)

        while True:

            # Accept a connection (connection = a new socket used to communicate with clients, add = the client IP and port num)
            connection, address = server.accept()

            # Print client address
            print(f"Client address: {address}")

            # Handle the client using a context manager
            handle_client(connection)


if __name__ == "__main__":
    start_server()