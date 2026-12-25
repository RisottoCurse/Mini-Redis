import threading
import time 

def background_worker():
    counter = 0
    while True:
        counter += 1
        print(f"[{threading.current_thread().name}] Execution {counter}")
        time.sleep(10)


worker = threading.Thread(target=background_worker, daemon=True, name="ExpirationWorker")

worker.start()

while True:
    command = input("Mini-redis> ")

    if command.upper() == "EXIT":
        break

    print(f"Received command: {command}")