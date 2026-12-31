import pytest
from io import BytesIO

from mini_redis.protocol import (
    encode_simple_string,
    encode_error,
    encode_integer,
    encode_bulk_string,
    encode_array,
    decode_resp, 
    RESPError
)

def test_encode_simple_string():
    assert encode_simple_string("OK") == b"+OK\r\n"


def test_encode_error():
    assert encode_error("ERR unknown command") == (
        b"-ERR unknown command\r\n"
    )


def test_encode_integer():
    assert encode_integer(42) == b":42\r\n"


def test_encode_negative_integer():
    assert encode_integer(-2) == b":-2\r\n"


def test_encode_bulk_string():
    assert encode_bulk_string("Art") == b"$3\r\nArt\r\n"


def test_encode_empty_bulk_string():
    assert encode_bulk_string("") == b"$0\r\n\r\n"


def test_encode_null_bulk_string():
    assert encode_bulk_string(None) == b"$-1\r\n"


def test_encode_unicode_bulk_string():
    assert encode_bulk_string("café") == b"$5\r\ncaf\xc3\xa9\r\n"


def test_encode_array():
    assert encode_array(["GET", "name"]) == (
        b"*2\r\n$3\r\nGET\r\n$4\r\nname\r\n"
    )


def test_encode_empty_array():
    assert encode_array([]) == b"*0\r\n"

@pytest.mark.parametrize(
    "encoded, expected",
    [
        (b"+OK\r\n", "OK"),
        (b"+PONG\r\n", "PONG"),
        (b":42\r\n", 42),
        (b":-2\r\n", -2),
        (b"$3\r\nArt\r\n", "Art"),
        (b"$0\r\n\r\n", ""),
        (b"$-1\r\n", None),
        (b"$5\r\ncaf\xc3\xa9\r\n", "café"),
        (b"*0\r\n", []),
        (
            b"*2\r\n$3\r\nGET\r\n$4\r\nname\r\n",
            ["GET", "name"]
        ),
    ]
)

def test_decode_resp(encoded, expected):

    reader = BytesIO(encoded)

    assert decode_resp(reader) == expected


def test_decode_error():

    reader = BytesIO(b"-ERR unknown command\r\n")

    with pytest.raises(RESPError, match="ERR unknown command"):
        decode_resp(reader)


def test_decode_closed_connection():

    reader = BytesIO(b"")

    with pytest.raises(EOFError):
        decode_resp(reader)


def test_decode_invalid_prefix():

    reader = BytesIO(b"?HELLO\r\n")

    with pytest.raises(ValueError):
        decode_resp(reader)


def test_decode_incomplete_bulk_string():

    reader = BytesIO(b"$10\r\nArt")

    with pytest.raises(EOFError):
        decode_resp(reader)

def test_array_round_trip():

    original = ["SET", "name", "Art Vandelay"]

    encoded = encode_array(original)

    decoded = decode_resp(BytesIO(encoded))

    assert decoded == original