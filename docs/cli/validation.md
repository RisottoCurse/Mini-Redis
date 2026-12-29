# Input validation and exceptions

[All topics](../README.md)

Validation checks whether input satisfies a command’s rules before the engine changes data. An exception signals that an operation could not complete.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `len(args)` | Distinguish SET key value from SET key value EX seconds. |
| `int(text)` | Parse an integer duration. Invalid text raises ValueError. |
| `raise ValueError(...)` | Reject an invalid keyword or nonpositive SET duration. |
| `except ValueError` | Catch a parsing error at the CLI boundary and display its message. |
| `raise` | Propagate the current exception after cleanup without replacing it. |

## Example

This example isolates the validation for the four-argument form of SET.

```python
def parse_set_ex(args):
    if len(args) != 4 or args[2].upper() != "EX":
        raise ValueError("Expected SET key value EX seconds")
    seconds = int(args[3])
    if seconds <= 0:
        raise ValueError("Expiration time must be greater than 0")
    return args[0], args[1], seconds
```

## What to watch for

If SET name George EX zero fails, the original name must survive. Parse the whole command first. EXPIRE has different rules and deletes an existing key immediately for zero or negative durations.

Next → [Automated testing with pytest](../testing/pytest.md)
