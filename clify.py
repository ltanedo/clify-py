"""
clify.py - A Python module to turn any Python module into a CLI

This module automatically generates command-line interfaces for Python modules
by introspecting their public functions and converting them to CLI commands.

Features:
- Automatically discovers public functions (those in __all__ or not starting with _)
- Converts function parameters to CLI arguments with proper type hints
- Supports type safety with str, int, float, bool type hints
- Generates help text from docstrings
- Handles optional parameters with defaults
- Shows all available functions when no command is given or --help is used

Usage:
    from clify import clify
    
    # In your module's main function:
    if __name__ == "__main__":
        clify()  # Automatically uses the current module
        
    # Or explicitly pass a module:
    clify(module=some_module)
"""

import argparse
import inspect
import sys
from typing import Any, Dict, List, Optional, Union

# Handle different Python versions for type hints
try:
    from typing import get_type_hints, get_origin, get_args
except ImportError:
    # Fallback for older Python versions
    def get_type_hints(func):
        return getattr(func, '__annotations__', {})
    def get_origin(tp):
        return getattr(tp, '__origin__', None)
    def get_args(tp):
        return getattr(tp, '__args__', ())


def _get_public_functions(module: Any) -> Dict[str, Any]:
    """Get all public functions from a module.
    
    Returns functions that are either:
    1. Listed in __all__ if it exists
    2. Don't start with underscore if __all__ doesn't exist
    """
    functions = {}
    
    # Get all callable attributes
    all_attrs = {name: getattr(module, name) for name in dir(module) 
                 if callable(getattr(module, name))}
    
    # Filter based on __all__ or public naming convention
    if hasattr(module, '__all__'):
        # Use __all__ to determine public functions
        for name in module.__all__:
            if name in all_attrs and callable(all_attrs[name]):
                functions[name] = all_attrs[name]
    else:
        # Use naming convention (no leading underscore)
        for name, func in all_attrs.items():
            if not name.startswith('_') and inspect.isfunction(func):
                functions[name] = func
    
    return functions


def _get_function_signature(func: Any) -> inspect.Signature:
    """Get the signature of a function."""
    return inspect.signature(func)


def _get_type_converter(param_type: Any) -> Any:
    """Get the appropriate type converter for a parameter type."""
    if param_type == str or param_type is None:
        return str
    elif param_type == int:
        return int
    elif param_type == float:
        return float
    elif param_type == bool:
        return lambda x: x.lower() in ('true', '1', 'yes', 'on')
    else:
        # For complex types, default to string
        return str


def _add_function_subparser(subparsers: Any, func_name: str, func: Any) -> None:
    """Add a subparser for a specific function."""
    # Get function signature and type hints
    sig = _get_function_signature(func)
    type_hints = {}
    try:
        type_hints = get_type_hints(func)
    except (NameError, AttributeError):
        # If type hints can't be resolved, continue without them
        pass
    
    # Create subparser
    func_parser = subparsers.add_parser(func_name, help=_get_function_help(func))
    
    # Add arguments for each parameter
    for param_name, param in sig.parameters.items():
        param_type = type_hints.get(param_name)
        type_converter = _get_type_converter(param_type)
        
        # Determine if parameter is required
        has_default = param.default != inspect.Parameter.empty
        
        # Create argument name
        arg_name = f"--{param_name.replace('_', '-')}"
        
        # Add argument
        if param_type == bool:
            # Boolean parameters become flags
            if has_default and param.default:
                # If default is True, create a --no-param flag
                func_parser.add_argument(
                    f"--no-{param_name.replace('_', '-')}", 
                    dest=param_name,
                    action='store_false',
                    help=f"Disable {param_name} (default: {param.default})"
                )
            else:
                # If default is False or no default, create a --param flag
                func_parser.add_argument(
                    arg_name,
                    action='store_true',
                    help=f"Enable {param_name}" + (f" (default: {param.default})" if has_default else "")
                )
        else:
            # Regular parameters
            kwargs = {
                'type': type_converter,
                'help': f"{param_name}" + (f" (type: {param_type.__name__})" if param_type else "")
            }
            
            if has_default:
                kwargs['default'] = param.default
                kwargs['help'] += f" (default: {param.default})"
            else:
                kwargs['required'] = True
            
            func_parser.add_argument(arg_name, **kwargs)


def _get_function_help(func: Any) -> str:
    """Extract help text from function docstring."""
    if func.__doc__:
        # Get first line of docstring
        first_line = func.__doc__.strip().split('\n')[0]
        return first_line
    return f"Execute {func.__name__}"


def _execute_function(func: Any, args: argparse.Namespace) -> Any:
    """Execute a function with the parsed arguments."""
    sig = _get_function_signature(func)
    kwargs = {}
    
    # Build kwargs from parsed arguments
    for param_name in sig.parameters.keys():
        if hasattr(args, param_name):
            kwargs[param_name] = getattr(args, param_name)
    
    # Call the function
    return func(**kwargs)


def start(module: Optional[Any] = None, argv: Optional[List[str]] = None) -> None:
    """Convert a Python module into a CLI.

    Args:
        module: The module to convert. If None, automatically detects the calling module.
        argv: Command line arguments. If None, uses sys.argv[1:].
    """
    if module is None:
        # Get the calling module automatically
        frame = inspect.currentframe().f_back
        module = inspect.getmodule(frame)
    
    if argv is None:
        argv = sys.argv[1:]
    
    # Get public functions
    functions = _get_public_functions(module)
    
    if not functions:
        print(f"No public functions found in module {module.__name__}")
        return
    
    # Create main parser
    module_name = getattr(module, '__name__', 'module')
    description = getattr(module, '__doc__', f"CLI for {module_name}")
    if description:
        description = description.strip().split('\n')[0]  # First line only
    
    parser = argparse.ArgumentParser(
        prog=module_name,
        description=description,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # Create subparsers for each function
    subparsers = parser.add_subparsers(
        dest='command',
        help='Available commands',
        metavar='COMMAND'
    )
    
    # Add each function as a subcommand
    for func_name, func in functions.items():
        _add_function_subparser(subparsers, func_name, func)
    
    # Parse arguments
    args = parser.parse_args(argv)
    
    # If no command specified, show help
    if not args.command:
        parser.print_help()
        return
    
    # Execute the requested function
    try:
        func = functions[args.command]
        result = _execute_function(func, args)
        
        # Print result if it's not None
        if result is not None:
            if isinstance(result, (dict, list)):
                import json
                print(json.dumps(result, indent=2, default=str))
            else:
                print(result)
                
    except Exception as e:
        print(f"Error executing {args.command}: {e}", file=sys.stderr)
        sys.exit(1)


# Convenience functions for direct usage
def main(module: Optional[Any] = None, argv: Optional[List[str]] = None) -> None:
    """Main entry point - alias for start()."""
    start(module=module, argv=argv)


def auto() -> None:
    """Automatically convert the calling module to CLI with no parameters needed.

    This is the simplest way to use clify - just call auto() and it will
    automatically detect the calling module and use sys.argv.

    Usage:
        if __name__ == "__main__":
            from clify import auto
            auto()
    """
    # Get the calling module automatically
    frame = inspect.currentframe().f_back
    calling_module = inspect.getmodule(frame)
    start(module=calling_module, argv=None)


# Backward compatibility alias
def clify(module: Optional[Any] = None, argv: Optional[List[str]] = None) -> None:
    """Backward compatibility alias for start()."""
    start(module=module, argv=argv)


if __name__ == "__main__":
    # Demo: if run directly, show help
    print("clify.py - Convert Python modules to CLI")
    print("Usage: from clify import start; start()")
    print("   or: from clify import auto; auto()")
    print("   or: from clify import clify; clify()  # backward compatibility")
