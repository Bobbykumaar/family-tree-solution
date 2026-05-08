"""
RelationshipService — OOP Strategy Pattern for relationship resolution.

Design:
  - RelationshipStrategy is an abstract base class (interface) with one method: execute()
  - Each relationship type is a concrete class implementing RelationshipStrategy
  - RelationshipRegistry maps string names to strategy instances
  - RelationshipService is the thin orchestrator: look up person, look up strategy, execute

SOLID principles applied:
  S — Each strategy class has exactly one job (resolve one relationship)
  O — Open for extension (new class + registration), closed for modification
  L — Every strategy is substitutable for RelationshipStrategy without breaking callers
  I — RelationshipStrategy is a minimal single-method interface
  D — RelationshipService depends on the abstract RelationshipStrategy, not concrete classes

Adding a new relationship = subclass RelationshipStrategy, register one instance. Done.

Relationship definitions (spec):
  Son              → male children
  Daughter         → female children
  Siblings         → same-mother children, excluding self
  Paternal-Uncle   → father's brothers
  Maternal-Uncle   → mother's brothers
  Paternal-Aunt    → father's sisters
  Maternal-Aunt    → mother's sisters
  Sister-In-Law    → spouse's sisters + wives of male siblings
  Brother-In-Law   → spouse's brothers + husbands of female siblings
  Grand-Son        → male grandchildren
  Grand-Daughter   → female grandchildren
"""

from __future__ import annotations

import abc
from typing import Dict, List

from src.models.exceptions import PersonNotFoundError, UnknownRelationshipError
from src.models.family_tree import FamilyTree
from src.models.person import Person


# ===========================================================================
# Abstract base — the Strategy interface every relationship class must honour
# ===========================================================================

class RelationshipStrategy(abc.ABC):
    """
    Interface for all relationship traversal strategies.

    Concrete subclasses implement execute() to return the list of people
    who satisfy the relationship relative to the given person.
    """

    @abc.abstractmethod
    def execute(self, person: Person) -> List[Person]:
        """
        Resolve the relationship for `person`.

        Args:
            person: The person to query from.

        Returns:
            Ordered list of related people (insertion order, no duplicates).
        """


# ===========================================================================
# Concrete strategies — one class per relationship, no if/elif chains
# ===========================================================================

class SonStrategy(RelationshipStrategy):
    """Returns the male children of the given person."""

    def execute(self, person: Person) -> List[Person]:
        return person.sons


class DaughterStrategy(RelationshipStrategy):
    """Returns the female children of the given person."""

    def execute(self, person: Person) -> List[Person]:
        return person.daughters


class SiblingsStrategy(RelationshipStrategy):
    """Returns all siblings sharing the same mother, excluding self."""

    def execute(self, person: Person) -> List[Person]:
        return person.siblings


class PaternalUncleStrategy(RelationshipStrategy):
    """Father's brothers."""

    def execute(self, person: Person) -> List[Person]:
        if person.father is None:
            return []
        return person.father.brothers


class MaternalUncleStrategy(RelationshipStrategy):
    """Mother's brothers."""

    def execute(self, person: Person) -> List[Person]:
        if person.mother is None:
            return []
        return person.mother.brothers


class PaternalAuntStrategy(RelationshipStrategy):
    """Father's sisters."""

    def execute(self, person: Person) -> List[Person]:
        if person.father is None:
            return []
        return person.father.sisters


class MaternalAuntStrategy(RelationshipStrategy):
    """Mother's sisters."""

    def execute(self, person: Person) -> List[Person]:
        if person.mother is None:
            return []
        return person.mother.sisters


class SisterInLawStrategy(RelationshipStrategy):
    """
    Spouse's sisters  +  wives (female spouses) of male siblings.

    Deduplication preserves insertion order.
    """

    def execute(self, person: Person) -> List[Person]:
        results: List[Person] = []

        # Part 1: spouse's sisters
        if person.spouse is not None:
            results.extend(person.spouse.sisters)

        # Part 2: wives of male siblings
        for sibling in person.siblings:
            if sibling.is_male and sibling.spouse is not None and sibling.spouse.is_female:
                results.append(sibling.spouse)

        return _deduplicate(results)


class BrotherInLawStrategy(RelationshipStrategy):
    """
    Spouse's brothers  +  husbands (male spouses) of female siblings.

    Deduplication preserves insertion order.
    """

    def execute(self, person: Person) -> List[Person]:
        results: List[Person] = []

        # Part 1: spouse's brothers
        if person.spouse is not None:
            results.extend(person.spouse.brothers)

        # Part 2: husbands of female siblings
        for sibling in person.siblings:
            if sibling.is_female and sibling.spouse is not None and sibling.spouse.is_male:
                results.append(sibling.spouse)

        return _deduplicate(results)


class GrandSonStrategy(RelationshipStrategy):
    """Male grandchildren — male children of any child."""

    def execute(self, person: Person) -> List[Person]:
        return [grandson for child in person.children for grandson in child.sons]


class GrandDaughterStrategy(RelationshipStrategy):
    """Female grandchildren — female children of any child."""

    def execute(self, person: Person) -> List[Person]:
        return [gd for child in person.children for gd in child.daughters]


# ===========================================================================
# Shared utility — used by any strategy that may produce duplicates
# ===========================================================================

def _deduplicate(persons: List[Person]) -> List[Person]:
    """Return a deduplicated list preserving original insertion order."""
    seen: set = set()
    unique: List[Person] = []
    for p in persons:
        if p.name not in seen:
            seen.add(p.name)
            unique.append(p)
    return unique


# ===========================================================================
# Registry — the single place that maps string keys to strategy instances.
#
# To add a new relationship:
#   1. Write a new class above inheriting from RelationshipStrategy
#   2. Add one line here: "Relationship-Name": NewStrategy()
#   Nothing else changes.
# ===========================================================================

class RelationshipRegistry:
    """
    Maps relationship name strings to their strategy instances.

    Using a class (rather than a bare dict) allows:
      - Type-safe registration via register()
      - A clear description() introspection hook for documentation/interviews
      - Easy subclassing or mocking in tests
    """

    def __init__(self) -> None:
        self._registry: Dict[str, RelationshipStrategy] = {}

    def register(self, name: str, strategy: RelationshipStrategy) -> None:
        """Register a named strategy. Overwrites if name already exists."""
        self._registry[name] = strategy

    def resolve(self, name: str) -> RelationshipStrategy:
        """
        Return the strategy for the given relationship name.

        Raises:
            UnknownRelationshipError: if no strategy is registered.
        """
        strategy = self._registry.get(name)
        if strategy is None:
            raise UnknownRelationshipError(name)
        return strategy

    def supported(self) -> List[str]:
        """Return all registered relationship names."""
        return list(self._registry.keys())


def build_default_registry() -> RelationshipRegistry:
    """
    Factory that constructs and returns the default populated registry.

    Separating construction from usage means tests can build custom
    registries without touching this function.
    """
    registry = RelationshipRegistry()
    registry.register("Son",            SonStrategy())
    registry.register("Daughter",       DaughterStrategy())
    registry.register("Siblings",       SiblingsStrategy())
    registry.register("Paternal-Uncle", PaternalUncleStrategy())
    registry.register("Maternal-Uncle", MaternalUncleStrategy())
    registry.register("Paternal-Aunt",  PaternalAuntStrategy())
    registry.register("Maternal-Aunt",  MaternalAuntStrategy())
    registry.register("Sister-In-Law",  SisterInLawStrategy())
    registry.register("Brother-In-Law", BrotherInLawStrategy())
    registry.register("Grand-Son",      GrandSonStrategy())
    registry.register("Grand-Daughter", GrandDaughterStrategy())
    return registry


# ===========================================================================
# Service — thin orchestration layer
# Depends on abstractions (FamilyTree + RelationshipRegistry), not concretions
# ===========================================================================

class RelationshipService:
    """
    Resolves relationship queries against the family tree.

    Depends on:
      - FamilyTree   for person lookup  (Repository abstraction)
      - RelationshipRegistry  for strategy lookup  (Strategy abstraction)

    This class contains zero relationship logic — it only coordinates.
    """

    def __init__(self, family_tree: FamilyTree,
                 registry: RelationshipRegistry | None = None) -> None:
        self._tree = family_tree
        # Accepts an injected registry (testable) or builds the default one
        self._registry = registry if registry is not None else build_default_registry()

    def get_relationship(self, name: str, relationship: str) -> List[Person]:
        """
        Return all people matching `relationship` relative to `name`.

        Raises:
            PersonNotFoundError:      if `name` is not in the tree.
            UnknownRelationshipError: if `relationship` is not registered.
        """
        person = self._tree.find(name)            # raises PersonNotFoundError if absent
        strategy = self._registry.resolve(relationship)  # raises UnknownRelationshipError if absent
        return strategy.execute(person)

    def supported_relationships(self) -> List[str]:
        """Returns all registered relationship names."""
        return self._registry.supported()
