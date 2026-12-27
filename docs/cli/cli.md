# Command parsing with shlex

[All topics](../README.md)

A command-line interface (CLI) accepts text and dispatches operations to the engine. Tokenisation separates the command and its arguments while respecting quoted strings.

## Methods and tools

| Method or expression | Purpose in Mini-Redis |
| --- | --- |
| `input()` | Read one command line. |
| `shlex.split(line)` | Preserve spaces inside a quoted argument and recognise empty quoted strings. |
| `tokens[0].upper()` | Normalise the command name after checking for an empty token list. |
| `tokens[1:]` | Collect the remaining arguments without changing their case. |
| `db.set(*args)` | Unpack two validated strings into separate positional arguments. |

## Example

```python
import shlex

line = 'SET name "Art Vandelay"'
assert line.split() == ["SET", "name", '"Art', 'Vandelay"']
assert shlex.split(line) == ["SET", "name", "Art Vandelay"]
```

## What to watch for

For the quoted example, args contains two strings. Calling db.set(args) passes one list. Calling db.set(*args) supplies the key and value separately. Catch ValueError from unmatched quotes so the next command can still run.

Next → [Input validation and exceptions](validation.md)
