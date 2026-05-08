"""
Domain model for a Person in the family tree.

Design notes:
- Uses dataclass for clean, readable value-object semantics
- Spouse and children are stored by reference (composition)
- Children list preserves insertion order (required by spec)
- Gender is an enum to prevent stringly-typed bugs
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class Gender(Enum):
    MALE = "Male"
    FEMALE = "Female"

    @classmethod
    def from_string(cls, value: str) -> "Gender":
        """Case-insensitive factory to parse gender from input strings."""
        try:
            return cls(value.capitalize())
        except ValueError:
            raise ValueError(f"Unknown gender: '{value}'. Expected 'Male' or 'Female'.")


@dataclass
class Person:
    """
    Represents a single member of the family tree.

    Attributes:
        name:     Unique identifier for this person.
        gender:   The person's gender (Male or Female).
        spouse:   Optional reference to their partner.
        children: Ordered list of their children (insertion order matters).
        mother:   Optional reference to their biological mother.
        father:   Optional reference to their biological father.
    """

    name: str
    gender: Gender
    spouse: Optional["Person"] = field(default=None, repr=False)
    children: List["Person"] = field(default_factory=list, repr=False)
    mother: Optional["Person"] = field(default=None, repr=False)
    father: Optional["Person"] = field(default=None, repr=False)

    # ------------------------------------------------------------------
    # Convenience properties — keep traversal logic readable in services
    # ------------------------------------------------------------------

    @property
    def is_male(self) -> bool:
        return self.gender == Gender.MALE

    @property
    def is_female(self) -> bool:
        return self.gender == Gender.FEMALE

    @property
    def sons(self) -> List["Person"]:
        return [c for c in self.children if c.is_male]

    @property
    def daughters(self) -> List["Person"]:
        return [c for c in self.children if c.is_female]

    @property
    def siblings(self) -> List["Person"]:
        """All siblings, excluding self, in insertion order."""
        if self.mother is None:
            return []
        return [c for c in self.mother.children if c is not self]

    @property
    def brothers(self) -> List["Person"]:
        return [s for s in self.siblings if s.is_male]

    @property
    def sisters(self) -> List["Person"]:
        return [s for s in self.siblings if s.is_female]

    def __hash__(self) -> int:
        # Name is unique across the tree — safe to hash on it
        return hash(self.name)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Person):
            return NotImplemented
        return self.name == other.name

    def __repr__(self) -> str:
        return f"Person(name={self.name!r}, gender={self.gender.value})"
