import socket
import shlex

from mini_redis.protocol import (
    encode_array,
    decode_resp,
    RESPError,
)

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
                        
                    try:
                        parts = shlex.split(command)

                    except ValueError as e:
                        print(f"ERR {e}")
                        continue

                    # encode and send command
                    client.sendall(encode_array(parts))

                    # decode server response 
                    try:
                        response = decode_resp(reader)

                    except RESPError as e:
                        print(e)
                        continue

                    except EOFError:
                        print("Server disconnected")
                        break

                    except ValueError as e:
                        print(f"Invalid server response: {e}")
                        break

                    # Display response
                    if response is None:
                        print("(nil)")
                    else:
                        print(response)

    except ConnectionRefusedError:
        print("Could not connect to Mini-Redis")
    
    except (ConnectionResetError, BrokenPipeError):
        print("Connection to server lost")

    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")

if __name__ == "__main__":
    start_client()