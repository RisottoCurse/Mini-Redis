from typing import BinaryIO

class RESPError(Exception):
    pass


def decode_resp(reader: BinaryIO):

    # Reads until first '\r\n'
    line = reader.readline()

    if not line:
        raise EOFError("Connection closed")

    if not line.endswith(b"\r\n"):
        raise ValueError("Invalid RESP header")

    prefix = line[:1]
    content = line[1:-2]

    # Simple string
    if prefix == b"+":
        return content.decode("utf-8")

    # Error
    if prefix == b"-":
        raise RESPError(content.decode("utf-8"))

    # Integer
    if prefix == b":":
        return int(content)

    # Bulk string
    if prefix == b"$":

        length = int(content)

        if length == -1:
            return None

        if length < 0:
            raise ValueError("Invalid bulk string length")

        data = reader.read(length)

        if len(data) != length:
            raise EOFError("Incomplete bulk string")

        if reader.read(2) != b"\r\n":
            raise ValueError("Invalid bulk string ending")

        return data.decode("utf-8")

    # Array
    if prefix == b"*":

        length = int(content)

        if length < 0:
            raise ValueError("Invalid array length")

        return [decode_resp(reader) for _ in range(length)]

    raise ValueError("Unknown RESP data type")





def encode_simple_string(value: str) -> bytes:

    return f"+{value}\r\n".encode("utf-8")


def encode_error(message: str) -> bytes:

    return f"-{message}\r\n".encode("utf-8")

    
def encode_integer(value: int) -> bytes:

    return f":{value}\r\n".encode("utf-8")


def encode_bulk_string(value: str | None) -> bytes:

    if value is None:
        return f"$-1\r\n".encode("utf-8")
    elif value == "":
        return f"$0\r\n\r\n".encode("utf-8")


    return f"${len(value.encode("utf-8"))}\r\n{value}\r\n".encode("utf-8")


def encode_array(values: list[str]) -> bytes:

    header = f"*{len(values)}\r\n".encode("utf-8")

    payload = b"".join(encode_bulk_string(value) for value in values)

    return header + payload


    