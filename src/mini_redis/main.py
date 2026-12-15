from mini_redis.storage import StorageEngine

def main() -> None:

    db = StorageEngine()

    db.set("name", "Alice")
    db.set("city", "London")

    print(db.get("name"))
    print(db.get("city"))
    print(db.get("unknown"))

    print(db.exists("name"))
    print(db.exists("unknown"))

    print(db.keys())
    print(db.size())

    print(db.delete("name"))
    print(db.delete("unknown"))

    print(db.get("name"))
    print(db.size())

    db.clear()

    print(db.size())


if __name__ == "__main__":
    main()

