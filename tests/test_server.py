import socket
import threading
import time

import pytest

from mini_redis.storage import StorageEngine
from mini_redis.persistence import PersistenceManager
from mini_redis.expiration import ExpirationWorker
from mini_redis.commands import CommandProcessor
from mini_redis.server import handle_client
from mini_redis.protocol import (
    encode_array,
    decode_resp,
    RESPError,
)

@pytest.fixture
def server(tmp_path):

    db = StorageEngine()
    persistence = PersistenceManager(tmp_path / "dump.json")
    processor = CommandProcessor(db, persistence)
    worker = ExpirationWorker(db, interval=0.1)

    stop_event = threading.Event()

    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    ) as listener:

        listener.bind(("127.0.0.1", 0))
        listener.listen()
        listener.settimeout(0.2)

        address = listener.getsockname()

        def run_server():

            while not stop_event.is_set():

                try:
                    connection, _ = listener.accept()

                except socket.timeout:
                    continue

                with connection:
                    connection.settimeout(3)

                    try:
                        handle_client(connection, processor)

                    except (ConnectionError, socket.timeout):
                        continue

        thread = threading.Thread(target=run_server)

        worker.start()
        thread.start()

        try:
            yield address

        finally:
            stop_event.set()
            thread.join(timeout=5)
            worker.stop()

            assert not thread.is_alive()


@pytest.fixture
def client(server):

    with socket.create_connection(server, timeout=3) as connection:

        with connection.makefile("rb") as reader:

            def send_command(*args):

                request = encode_array(list(args))

                connection.sendall(request)

                return decode_resp(reader)

            yield send_command


def test_ping(client):

    response = client("PING")

    assert response == "PONG"

def test_set_and_get(client):

    assert client("SET", "name", "Art") == "OK"

    assert client("GET", "name") == "Art"


def test_get_missing_key(client):

    assert client("GET", "missing") is None


def test_multiple_commands(client):

    assert client("PING") == "PONG"

    assert client("SET", "name", "Art") == "OK"

    assert client("GET", "name") == "Art"

    assert client("DEL", "name") == 1

    assert client("GET", "name") is None


def test_unknown_command(client):

    with pytest.raises(RESPError, match="ERR command not found"):
        client("UNKNOWN")


def test_connection_survives_error(client):

    with pytest.raises(RESPError):
        client("UNKNOWN")

    assert client("PING") == "PONG"






def test_overwrite_key(client):
    
    assert client("SET", "name", "Art") == "OK"

    assert client("SET", "name", "Vandelay") == "OK"

    assert client("GET", "name") == "Vandelay"

def test_delete_existing_key(client):

    assert client("SET", "name", "Art") == "OK"

    assert client("DEL", "name") == 1

    assert client("GET", "name") is None



def test_delete_missing_key(client):

    assert client("DEL", "name") == 0
    

def test_exists(client):

    assert client("EXISTS", "name") == 0

    assert client("SET", "name", "Art") == "OK"

    assert client("EXISTS", "name") == 1

    assert client("DEL", "name") == 1

    assert client("EXISTS", "name") == 0

def test_dbsize(client):
    
    assert client("SET", "name", "Art") == "OK"

    assert client("DBSIZE") == 1

    assert client("SET", "city", "London") == "OK"

    assert client("DBSIZE") == 2


def test_flushall(client):
    assert client("SET", "name", "Art") == "OK"

    assert client("SET", "city", "London") == "OK"

    assert client("DBSIZE") == 2

    assert client("FLUSHALL") == "OK"

    assert client("DBSIZE") == 0


def test_keys(client):

    assert client("KEYS") == []

    assert client("SET", "name", "Art") == "OK"
    assert client("SET", "city", "London") == "OK"

    assert set(client("KEYS")) == {"name", "city"}


def test_set_with_expiration(client):

    assert client("SET", "name", "Art", "EX", "1") == "OK"

    assert client("GET", "name") == "Art"

    time.sleep(1.1)

    assert client("GET", "name") is None

    assert client("EXISTS", "name") == 0

    assert client("DBSIZE") == 0


def test_ttl_permanent_key(client):

    assert client("SET", "name", "Art") == "OK"

    assert client("TTL", "name") == -1


def test_ttl_missing_key(client):

    assert client("TTL", "missing") == -2


@pytest.mark.parametrize("value", [
    "café",
    "你好",
    "こんにちは",
    "🚀",
    "München",
])
def test_unicode_value(client, value):

    assert client("SET", "name", value) == "OK"

    assert client("GET", "name") == value


def test_value_with_spaces(client):

    assert client("SET", "name", "Art Vandelay") == "OK"

    assert client("GET", "name") == "Art Vandelay"


def test_save_and_load(client):

    # Arrange
    assert client("SET", "name", "Art") == "OK"

    assert client("SAVE") == "OK"

    # Modify database after saving
    assert client("SET", "name", "Vandelay") == "OK"
    assert client("SET", "city", "London") == "OK"

    assert client("DBSIZE") == 2

    # Act
    assert client("LOAD") == "OK"

    # Assert
    assert client("GET", "name") == "Art"

    assert client("GET", "city") is None

    assert client("DBSIZE") == 1

@pytest.mark.parametrize("command", [
    ("PING", "extra"),
    ("SET",),
    ("SET", "name"),
    ("GET",),
    ("GET", "name", "extra"),
    ("DEL",),
    ("EXISTS",),
    ("KEYS", "extra"),
    ("DBSIZE", "extra"),
    ("FLUSHALL", "extra"),
    ("EXPIRE", "name"),
    ("TTL",),
    ("SAVE", "extra"),
    ("LOAD", "extra"),
])
def test_invalid_argument_count(client, command):

    with pytest.raises(
        RESPError,
        match="ERR wrong number of arguments"
    ):
        client(*command)


def test_client_reconnection(server):

    # First connection
    with socket.create_connection(server, timeout=3) as connection:

        with connection.makefile("rb") as reader:

            connection.sendall(
                encode_array(["SET", "name", "Art"])
            )

            assert decode_resp(reader) == "OK"

    # Second connection
    with socket.create_connection(server, timeout=3) as connection:

        with connection.makefile("rb") as reader:

            connection.sendall(
                encode_array(["GET", "name"])
            )

            assert decode_resp(reader) == "Art"