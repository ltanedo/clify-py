# clify.py - Turn Any Python Module Into a CLI

`clify.py` is a Python module that automatically converts any Python module into a command-line interface (CLI). It introspects your module's public functions and creates CLI commands with proper argument parsing, type safety, and help text.

## Features

- **Automatic CLI Generation**: Converts any Python module into a CLI without manual configuration
- **Type Safety**: Supports type hints for `str`, `int`, `float`, and `bool` parameters
- **Smart Function Discovery**: Uses `__all__` if available, otherwise discovers public functions (non-underscore prefixed)
- **Help Generation**: Automatically generates help text from function docstrings
- **Default Values**: Handles optional parameters with default values
- **Boolean Flags**: Converts boolean parameters into CLI flags

## Quick Start

### 1. Simplest Usage (Recommended)

Add these lines to any Python module:

```python
if __name__ == "__main__":
    from clify import auto
    auto()  # Just 2 lines - everything is automatic!
```

### 1b. Alternative Simple Usage

```python
if __name__ == "__main__":
    from clify import start
    start()  # Module is automatically detected
```

### 2. Example Module

```python
# example.py
def greet(name: str, greeting: str = "Hello") -> str:
    """Greet someone with a custom greeting."""
    return f"{greeting}, {name}!"

def add_numbers(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b

def is_positive(number: float, verbose: bool = False) -> bool:
    """Check if a number is positive."""
    result = number > 0
    if verbose:
        print(f"Checking if {number} is positive: {result}")
    return result

__all__ = ["greet", "add_numbers", "is_positive"]

if __name__ == "__main__":
    from clify import auto
    auto()  # Simplest possible usage!
```

### 3. CLI Usage

```bash
# Show all available commands
python example.py --help

# Call specific functions
python example.py greet --name "World"
python example.py greet --name "Alice" --greeting "Hi"
python example.py add-numbers --a 5 --b 3
python example.py is-positive --number 42 --verbose
```

## Function to CLI Mapping

| Python Function | CLI Command | Example |
|----------------|-------------|---------|
| `func(arg)` | `func --arg value` | `greet --name "Alice"` |
| `func(arg="default")` | `func [--arg value]` | `greet [--greeting "Hi"]` |
| `func(flag: bool = False)` | `func [--flag]` | `is_positive [--verbose]` |
| `func(flag: bool = True)` | `func [--no-flag]` | `process [--no-cache]` |

## Type Support

- **`str`**: String arguments (default type)
- **`int`**: Integer arguments with automatic conversion
- **`float`**: Float arguments with automatic conversion
- **`bool`**: Boolean flags (`--flag` or `--no-flag`)
- **Complex types**: Converted to strings

## Examples in This Repository

### 1. Environment Variables (`environ.py`)
```bash
python environ.py --help
python environ.py get --key PATH
python environ.py set --key FOO --value bar
python environ.py load-dotenv --path .env
```

### 2. Demo Module (`demo_module.py`)
```bash
python demo_module.py --help
python demo_module.py greet --name "World"
python demo_module.py calculate --operation add --a 5 --b 3
python demo_module.py count-words --text "Hello world" --case-sensitive
python demo_module.py create-user --username alice --email alice@example.com --age 25
```

### 3. Simple Test (`simple_test.py`)
```bash
python simple_test.py --help
python simple_test.py hello --name "Python"
python simple_test.py add-numbers --a 10 --b 20
python simple_test.py is-positive --number -5
```

## Usage Patterns

### Pattern 1: Simplest Usage (Recommended)
```python
if __name__ == "__main__":
    from clify import auto
    auto()  # Just 2 lines - everything is automatic!
```

### Pattern 2: Simple Usage
```python
if __name__ == "__main__":
    from clify import start
    start()  # Module is automatically detected
```

### Pattern 3: Custom Arguments
```python
def main(argv=None):
    from clify import start
    start(argv=argv)  # Module auto-detected, custom argv

if __name__ == "__main__":
    main()
```

### Pattern 4: External Module
```python
from clify import start
import my_module

start(module=my_module)  # Explicit module, auto argv
```

### Pattern 5: Full Control
```python
from clify import start
start(module=my_module, argv=['command', '--arg', 'value'])
```

### Pattern 6: Backward Compatibility
```python
from clify import clify
clify()  # Still works - alias for start()
```

## Requirements

- Python 3.6+
- No external dependencies (uses only standard library)

## How It Works

1. **Function Discovery**: Scans the module for public functions using `__all__` or naming conventions
2. **Signature Analysis**: Extracts function signatures and type hints using `inspect`
3. **Argument Parsing**: Creates `argparse` subparsers for each function
4. **Type Conversion**: Applies appropriate type converters based on type hints
5. **Execution**: Calls the requested function with parsed arguments

## Validation

Run the validation script to test clify functionality:

```bash
python validate_clify.py
```

This will test:
- Module import functionality
- Function discovery
- Type conversion
- Integration with existing modules

## ezenviron Integration

This repository also includes `ezenviron`, a Windows environment variable management module that now uses clify:

```bash
python -m ezenviron --help
python -m ezenviron get --key PATH
python -m ezenviron set --key FOO --value bar
```

## License

This project is open source. Feel free to use, modify, and distribute.
