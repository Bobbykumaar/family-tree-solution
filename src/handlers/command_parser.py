"""
CommandParser — converts raw text lines into typed Command objects.

Single Responsibility: this module only cares about parsing, not execution.
Keeps the rest of the application free of string manipulation.
"""

from __future__ import annotations

from typing import List, Optional

from src.handlers.commands import AddChildCommand, Command, GetRelationshipCommand


class ParseError(Exception):
    """Raised when a line cannot be parsed into a known command."""


class CommandParser:
    """
    Parses lines from the input file into Command objects.

    Supported formats (whitespace-separated tokens):
        ADD_CHILD  <MotherName>  <ChildName>  <Gender>
        GET_RELATIONSHIP  <Name>  <Relationship>

    Blank lines and lines starting with '#' are silently ignored.
    """

    ADD_CHILD_TOKEN = "ADD_CHILD"
    GET_RELATIONSHIP_TOKEN = "GET_RELATIONSHIP"

    def parse_line(self, line: str) -> Optional[Command]:
        """
        Parse a single line. Returns None for blank / comment lines.

        Raises:
            ParseError: if the line has an unknown verb or wrong arity.
        """
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            return None

        tokens = stripped.split()
        verb = tokens[0]

        if verb == self.ADD_CHILD_TOKEN:
            return self._parse_add_child(tokens)
        if verb == self.GET_RELATIONSHIP_TOKEN:
            return self._parse_get_relationship(tokens)

        raise ParseError(f"Unknown command verb: '{verb}'")

    def parse_file(self, filepath: str) -> List[Command]:
        """
        Read a file and return all parsed commands in order.

        Raises:
            FileNotFoundError: if the file path does not exist.
            ParseError:        if any line cannot be parsed.
        """
        with open(filepath, "r", encoding="utf-8") as fh:
            lines = fh.readlines()

        commands: List[Command] = []
        for line_number, line in enumerate(lines, start=1):
            try:
                cmd = self.parse_line(line)
                if cmd is not None:
                    commands.append(cmd)
            except ParseError as exc:
                raise ParseError(f"Line {line_number}: {exc}") from exc

        return commands

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_add_child(tokens: List[str]) -> AddChildCommand:
        if len(tokens) != 4:
            raise ParseError(
                f"ADD_CHILD expects 3 arguments (MotherName ChildName Gender), "
                f"got {len(tokens) - 1}."
            )
        _, mother_name, child_name, gender = tokens
        return AddChildCommand(
            mother_name=mother_name,
            child_name=child_name,
            gender=gender,
        )

    @staticmethod
    def _parse_get_relationship(tokens: List[str]) -> GetRelationshipCommand:
        if len(tokens) != 3:
            raise ParseError(
                f"GET_RELATIONSHIP expects 2 arguments (Name Relationship), "
                f"got {len(tokens) - 1}."
            )
        _, name, relationship = tokens
        return GetRelationshipCommand(name=name, relationship=relationship)
