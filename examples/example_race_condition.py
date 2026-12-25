import threading 
import time 

counter = 0
lock = threading.Lock()

def increment():
    global counter
    
    for _ in range(1000):
        with lock:
            current = counter
            time.sleep(0.0001)
            counter = current + 1


thread1 = threading.Thread(target=increment)
thread2 = threading.Thread(target=increment)

thread1.start()
thread2.start()

thread1.join()
thread2.join() 

print(f"Expected counter: {2000}")
print(f"Actual counter: {counter}")
