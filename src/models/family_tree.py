"""
FamilyTree — the in-memory repository for all Person nodes.

Responsibilities:
  - Store and look up Person objects by name (O(1) via dict)
  - Add a new child to a mother's family
  - Register married couples

This class knows nothing about relationships or commands — it is pure
data access / persistence logic (the Repository pattern).
"""

from __future__ import annotations

from typing import Dict, Optional

from src.models.exceptions import ChildAdditionError, PersonNotFoundError
from src.models.person import Gender, Person


class FamilyTree:
    """
    In-memory store of all Person nodes.

    The tree is keyed by name (names are unique in Lengaburu).
    """

    def __init__(self) -> None:
        self._members: Dict[str, Person] = {}

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def find(self, name: str) -> Person:
        """
        Return the Person with the given name.

        Raises:
            PersonNotFoundError: if no such person exists.
        """
        person = self._members.get(name)
        if person is None:
            raise PersonNotFoundError(name)
        return person

    def find_optional(self, name: str) -> Optional[Person]:
        """Return the Person or None — use when absence is not an error."""
        return self._members.get(name)

    def exists(self, name: str) -> bool:
        return name in self._members

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def add_person(self, name: str, gender: Gender, mother: Optional[Person] = None,
                   father: Optional[Person] = None) -> Person:
        """
        Create and register a new Person node.

        This is the *only* place Person objects are created, keeping
        construction centralised and consistent.
        """
        person = Person(name=name, gender=gender, mother=mother, father=father)
        self._members[name] = person
        return person

    def marry(self, person: Person, spouse: Person) -> None:
        """Link two people as spouses (bidirectional)."""
        person.spouse = spouse
        spouse.spouse = person

    def add_child(self, mother_name: str, child_name: str, child_gender: Gender) -> Person:
        """
        Add a child to a mother's family.

        Rules enforced:
          1. The mother must exist in the tree.
          2. The named parent must be female (children are added via the mother).
          3. The child's name must not already exist in the tree.

        Returns:
            The newly created child Person.

        Raises:
            PersonNotFoundError:  if mother_name is not in the tree.
            ChildAdditionError:   if the named person is male, or child already exists.
        """
        mother = self.find(mother_name)  # raises PersonNotFoundError if missing

        if mother.is_male:
            raise ChildAdditionError(
                f"'{mother_name}' is male — children can only be added through a mother."
            )

        if self.exists(child_name):
            raise ChildAdditionError(
                f"A person named '{child_name}' already exists in the family tree."
            )

        father = mother.spouse  # may be None
        child = self.add_person(child_name, child_gender, mother=mother, father=father)
        mother.children.append(child)

        # Also append to father's children list so father.children is consistent
        if father is not None:
            father.children.append(child)

        return child

    # ------------------------------------------------------------------
    # Introspection (useful for debugging / tests)
    # ------------------------------------------------------------------

    def all_members(self) -> list[Person]:
        return list(self._members.values())

    def size(self) -> int:
        return len(self._members)
