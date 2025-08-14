#!/usr/bin/env python3
"""
Demo module to showcase clify.py functionality

This module demonstrates various function signatures and types
that clify can handle automatically.
"""

from typing import Optional, List, Dict


def greet(name: str, greeting: str = "Hello") -> str:
    """Greet someone with a custom greeting.
    
    Args:
        name: The name of the person to greet
        greeting: The greeting to use (default: Hello)
    
    Returns:
        A greeting message
    """
    return f"{greeting}, {name}!"


def calculate(operation: str, a: float, b: float) -> float:
    """Perform a mathematical operation on two numbers.
    
    Args:
        operation: The operation to perform (add, subtract, multiply, divide)
        a: First number
        b: Second number
    
    Returns:
        The result of the operation
    """
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    else:
        raise ValueError(f"Unknown operation: {operation}")


def count_words(text: str, case_sensitive: bool = False) -> int:
    """Count the number of words in a text.
    
    Args:
        text: The text to analyze
        case_sensitive: Whether to consider case when counting
    
    Returns:
        The number of words
    """
    if not case_sensitive:
        text = text.lower()
    
    words = text.split()
    return len(words)


def create_user(username: str, email: str, age: int, active: bool = True) -> Dict[str, any]:
    """Create a user profile.
    
    Args:
        username: The username
        email: The email address
        age: The user's age
        active: Whether the user is active (default: True)
    
    Returns:
        A dictionary containing the user profile
    """
    return {
        "username": username,
        "email": email,
        "age": age,
        "active": active,
        "created_at": "2024-01-01"  # Simplified for demo
    }


def list_files(directory: str = ".", show_hidden: bool = False) -> List[str]:
    """List files in a directory.
    
    Args:
        directory: The directory to list (default: current directory)
        show_hidden: Whether to show hidden files
    
    Returns:
        A list of filenames
    """
    import os
    
    try:
        files = os.listdir(directory)
        if not show_hidden:
            files = [f for f in files if not f.startswith('.')]
        return sorted(files)
    except OSError as e:
        raise ValueError(f"Cannot list directory {directory}: {e}")


def process_data(input_file: str, output_file: Optional[str] = None, verbose: bool = False) -> str:
    """Process data from an input file.
    
    Args:
        input_file: Path to the input file
        output_file: Path to the output file (optional)
        verbose: Whether to show verbose output
    
    Returns:
        Status message
    """
    if verbose:
        print(f"Processing {input_file}...")
    
    # Simulate processing
    if output_file:
        return f"Processed {input_file} and saved to {output_file}"
    else:
        return f"Processed {input_file} (no output file specified)"


# Define which functions should be available as CLI commands
__all__ = [
    "greet",
    "calculate", 
    "count_words",
    "create_user",
    "list_files",
    "process_data"
]


def main():
    """Main entry point for CLI"""
    from clify import auto
    auto()  # Simplest possible usage!


if __name__ == "__main__":
    main()
