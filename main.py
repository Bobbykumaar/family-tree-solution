"""
main.py — Application entry point.

Wires together:
  1. Bootstrap: build the initial King Arthur family tree
  2. CommandParser: parse the input file
  3. CommandHandler: execute each command and print results

Usage:
    python main.py <path_to_input_file>

Example:
    python main.py input_files/sample.txt
"""

import sys

from src.bootstrap.seed import build_arthur_family_tree
from src.handlers.command_handler import CommandHandler
from src.handlers.command_parser import CommandParser, ParseError
from src.services.relationship_service import RelationshipService


def run(filepath: str) -> None:
    # 1. Build the initial tree
    tree = build_arthur_family_tree()

    # 2. Compose services
    rel_service = RelationshipService(tree)
    handler = CommandHandler(tree, rel_service)
    parser = CommandParser()

    # 3. Parse input file
    try:
        commands = parser.parse_file(filepath)
    except FileNotFoundError:
        print(f"ERROR: File not found: '{filepath}'", file=sys.stderr)
        sys.exit(1)
    except ParseError as exc:
        print(f"ERROR: Parse error — {exc}", file=sys.stderr)
        sys.exit(1)

    # 4. Execute commands and print results
    for command in commands:
        result = handler.execute(command)
        print(result)


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: python main.py <input_file>", file=sys.stderr)
        sys.exit(1)

    run(sys.argv[1])


if __name__ == "__main__":
    main()
