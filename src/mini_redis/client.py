import socket

HOST = "127.0.0.1" 
PORT = 6379
ADDR = (HOST, PORT)

def start_client() -> None:

    try:

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:

            # Connect to the server
            client.connect(ADDR)

            # Print connection confirmation
            print(f"Connected to Mini-Redis at {HOST}:{PORT}")

            with client.makefile("rb") as reader:

                while True:

                    # Read user input
                    command = input("mini-redis>").strip()

                    # Ignore empty commands
                    if command == "":
                        continue

                    # Handle EXIT locally 
                    if command.upper() == "EXIT":
                        print("\nGoodbye")
                        break

                    # Send command to server 
                    client.sendall(f"{command}\r\n".encode("utf-8"))

                    # Read server response
                    response = reader.readline()

                    # Check whether server disconnected
                    if not response:
                        print("Server disconnected")
                        break

                    # Decode and print response
                    print(response.decode("utf-8").strip())

    except ConnectionRefusedError:
        print("Could not connect to Mini-Redis")
    
    except (ConnectionResetError, BrokenPipeError):
        print("Connection to server lost")

    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye")

if __name__ == "__main__":
    start_client()