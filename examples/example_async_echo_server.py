import asyncio
import threading

HOST = "127.0.0.1"
PORT = 6380
ADDR = (HOST, PORT)



async def handle_client(
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter) -> None:
    


    addr = writer.get_extra_info("peername")

    print(f"Client connected: {addr}")
    print(f"Thread ID: {threading.get_ident()}")
    print(f"Task: {asyncio.current_task().get_name()}")
      
    try:     
        while True:

            data = await reader.readline()

            if not data:
                break

            print(f"Received {data!r} from {addr!r}")

            print(f"Send: {data!r}")

            writer.write(data)
            await writer.drain()

    except ConnectionError:
        print(f"ERR Connection Error")

    finally:
        print("Close the connection")
        writer.close()

        try:
            await writer.wait_closed()
        except ConnectionError:
            pass

        print(f"Client disconnected: {addr}")



async def main() -> None:

    server = await asyncio.start_server(handle_client, *ADDR)

    addr = ", ".join(str(sock.getsockname()) for sock in server.sockets)
    print(f"serving on {addr}")

    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutting down server")