"""
CommandHandler — dispatches typed Commands using a handler registry.

Design:
  - Each command type maps to a dedicated private handler method
  - A dispatch registry (dict keyed by command type) replaces isinstance chains
  - This mirrors the same Strategy/Registry pattern used in RelationshipService,
    making the architecture consistent and easy to explain in a review session

SOLID principles applied:
  S — CommandHandler only orchestrates; it does not contain business logic
  O — Registering a new command type = one new method + one registry entry
  D — Handler depends on FamilyTree and RelationshipService abstractions

Output contract (from spec):
  ADD_CHILD success          → "CHILD_ADDED"
  ADD_CHILD mother not found → "PERSON_NOT_FOUND"
  ADD_CHILD mother is male   → "CHILD_ADDITION_FAILED"
  GET_RELATIONSHIP success   → "Name1 Name2 ... NameN"
  GET_RELATIONSHIP empty     → "NONE"
  GET_RELATIONSHIP not found → "PERSON_NOT_FOUND"
"""

from __future__ import annotations

from typing import Callable, Dict, Type

from src.handlers.commands import AddChildCommand, Command, GetRelationshipCommand
from src.models.exceptions import (
    ChildAdditionError,
    PersonNotFoundError,
    UnknownRelationshipError,
)
from src.models.family_tree import FamilyTree
from src.models.person import Gender
from src.services.relationship_service import RelationshipService

# Type alias: a handler callable receives any Command subtype and returns a string
HandlerFn = Callable[[Command], str]


class CommandHandler:
    """
    Orchestrates command execution by delegating to a per-type handler registry.

    Constructor builds the dispatch table once; execute() performs a single
    dict lookup per call — O(1), no branching, trivially extensible.
    """

    def __init__(self, family_tree: FamilyTree,
                 relationship_service: RelationshipService) -> None:
        self._tree = family_tree
        self._rel_service = relationship_service

        # Dispatch table: Command class → bound handler method
        # To support a new command: add a method and one line here.
        self._dispatch: Dict[Type[Command], HandlerFn] = {
            AddChildCommand:        self._handle_add_child,
            GetRelationshipCommand: self._handle_get_relationship,
        }

    def execute(self, command: Command) -> str:
        """
        Dispatch a command to its registered handler and return output string.

        Raises:
            TypeError: if the command type has no registered handler (programming error).
        """
        handler = self._dispatch.get(type(command))
        if handler is None:
            raise TypeError(f"No handler registered for command type: {type(command).__name__}")
        return handler(command)

    # ------------------------------------------------------------------
    # Private handler methods — one per command type
    # ------------------------------------------------------------------

    def _handle_add_child(self, cmd: AddChildCommand) -> str:
        try:
            gender = Gender.from_string(cmd.gender)
            self._tree.add_child(cmd.mother_name, cmd.child_name, gender)
            return "CHILD_ADDED"
        except PersonNotFoundError:
            return "PERSON_NOT_FOUND"
        except (ChildAdditionError, ValueError):
            return "CHILD_ADDITION_FAILED"

    def _handle_get_relationship(self, cmd: GetRelationshipCommand) -> str:
        try:
            people = self._rel_service.get_relationship(cmd.name, cmd.relationship)
            if not people:
                return "NONE"
            return " ".join(p.name for p in people)
        except PersonNotFoundError:
            return "PERSON_NOT_FOUND"
        except UnknownRelationshipError as exc:
            return f"UNKNOWN_RELATIONSHIP: {exc.relationship}"
