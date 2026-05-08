"""
Command models — typed value objects for each supported command.

Parsing raw strings into domain commands here means the rest of the
application never has to deal with raw text or stringly-typed data.

This is essentially a mini Command pattern: each command carries exactly
the data it needs and nothing more.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Union


@dataclass(frozen=True)
class AddChildCommand:
    """Instruction to add a child to the family tree via the mother."""
    mother_name: str
    child_name: str
    gender: str   # kept as str here; FamilyTree.add_child validates via Gender.from_string


@dataclass(frozen=True)
class GetRelationshipCommand:
    """Instruction to query a relationship for a named person."""
    name: str
    relationship: str


# Union type used by the parser and dispatcher
Command = Union[AddChildCommand, GetRelationshipCommand]
