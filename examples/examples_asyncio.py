import asyncio 
import time

async def greet():
    print("Hello")
    await asyncio.sleep(2)
    print("World")

async def worker(name: str, delay: float):
    print(f"worker: {name} has started")
    # await asyncio.sleep(delay)
    time.sleep(delay)
    print(f"worker: {name} has finished")

async def main():
    # task1 = asyncio.create_task(worker("worker_A", 3))
    # task2 = asyncio.create_task(worker("worker_B", 2))
    # task3 = asyncio.create_task(worker("worker_C", 1))

    # await task1
    # await task2
    # await task3

    await asyncio.gather(worker("worker_A", 3), worker("worker_B", 2), worker("worker_C", 1))


asyncio.run(main())