"""
Domain exceptions for the family tree system.

Having a clear exception hierarchy lets callers handle errors precisely
without catching broad Exception types.
"""


class FamilyTreeError(Exception):
    """Base class for all family tree errors."""


class PersonNotFoundError(FamilyTreeError):
    """Raised when a person cannot be found in the family tree."""

    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Person not found: '{name}'")


class ChildAdditionError(FamilyTreeError):
    """Raised when a child cannot be added (e.g., mother is male)."""

    def __init__(self, reason: str) -> None:
        self.reason = reason
        super().__init__(f"Child addition failed: {reason}")


class UnknownRelationshipError(FamilyTreeError):
    """Raised when an unrecognised relationship type is queried."""

    def __init__(self, relationship: str) -> None:
        self.relationship = relationship
        super().__init__(f"Unknown relationship: '{relationship}'")
