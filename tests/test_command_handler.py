"""
Tests for CommandHandler — the top-level integration layer.
Uses the real Arthur tree to validate full end-to-end flows.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest
from src.bootstrap.seed import build_arthur_family_tree
from src.handlers.command_handler import CommandHandler
from src.handlers.commands import AddChildCommand, GetRelationshipCommand
from src.services.relationship_service import RelationshipService


def make_handler():
    tree = build_arthur_family_tree()
    svc = RelationshipService(tree)
    return CommandHandler(tree, svc), tree


class TestAddChildCommand(unittest.TestCase):

    def setUp(self):
        self.handler, self.tree = make_handler()

    def _add(self, mother, child, gender="Female"):
        return self.handler.execute(AddChildCommand(mother, child, gender))

    def test_valid_add_child_returns_child_added(self):
        result = self._add("Flora", "Minerva", "Female")
        self.assertEqual(result, "CHILD_ADDED")

    def test_add_to_nonexistent_mother_returns_person_not_found(self):
        result = self._add("Luna", "Lola", "Female")
        self.assertEqual(result, "PERSON_NOT_FOUND")

    def test_add_to_male_returns_child_addition_failed(self):
        result = self._add("Ted", "Bella", "Female")
        self.assertEqual(result, "CHILD_ADDITION_FAILED")

    def test_add_invalid_gender_returns_child_addition_failed(self):
        # Gender.from_string raises ValueError — should map to CHILD_ADDITION_FAILED
        result = self._add("Flora", "NewKid", "Robot")
        self.assertEqual(result, "CHILD_ADDITION_FAILED")

    def test_add_duplicate_child_name_returns_child_addition_failed(self):
        self._add("Flora", "Minerva", "Female")
        result = self._add("Flora", "Minerva", "Male")
        self.assertEqual(result, "CHILD_ADDITION_FAILED")

    def test_added_child_is_queryable_immediately(self):
        self._add("Flora", "Minerva", "Female")
        result = self.handler.execute(
            GetRelationshipCommand("Minerva", "Siblings")
        )
        # Minerva is now a sibling of Victoire, Dominique, Ted, Louis
        self.assertIn("Victoire", result)


class TestGetRelationshipCommand(unittest.TestCase):

    def setUp(self):
        self.handler, _ = make_handler()

    def _get(self, name, rel):
        return self.handler.execute(GetRelationshipCommand(name, rel))

    def test_valid_relationship_returns_names(self):
        result = self._get("Arthur", "Son")
        self.assertIn("Bill", result)
        self.assertIn("Ronald", result)

    def test_person_not_found_returns_person_not_found(self):
        result = self._get("Luna", "Siblings")
        self.assertEqual(result, "PERSON_NOT_FOUND")

    def test_empty_result_returns_none(self):
        result = self._get("Charlie", "Son")
        self.assertEqual(result, "NONE")

    def test_unknown_relationship_returns_unknown_message(self):
        result = self._get("Arthur", "Cousin")
        self.assertIn("UNKNOWN_RELATIONSHIP", result)

    def test_lily_sister_in_law(self):
        # Spec sample 3: GET_RELATIONSHIP Lily Sister-In-Law → Darcy Alice
        result = self._get("Lily", "Sister-In-Law")
        self.assertIn("Alice", result)

    def test_multiple_names_space_separated(self):
        result = self._get("Arthur", "Son")
        # Should be space-separated names
        names = result.split()
        self.assertGreater(len(names), 1)


class TestSpecSamples(unittest.TestCase):
    """Replicate every sample from the spec document verbatim."""

    def setUp(self):
        self.handler, _ = make_handler()

    def _exec(self, cmd_type, *args):
        if cmd_type == "ADD":
            return self.handler.execute(AddChildCommand(*args))
        return self.handler.execute(GetRelationshipCommand(*args))

    def test_sample_flora_minerva_then_remus_maternal_aunt(self):
        self.assertEqual(self._exec("ADD", "Flora", "Minerva", "Female"), "CHILD_ADDED")
        result = self._exec("GET", "Remus", "Maternal-Aunt")
        self.assertIn("Dominique", result)
        self.assertIn("Minerva", result)

    def test_sample_luna_not_found(self):
        self.assertEqual(self._exec("ADD", "Luna", "Lola", "Female"), "PERSON_NOT_FOUND")
        self.assertEqual(self._exec("GET", "Luna", "Maternal-Aunt"), "PERSON_NOT_FOUND")

    def test_sample_ted_is_male_fails(self):
        self.assertEqual(self._exec("ADD", "Ted", "Bella", "Female"), "CHILD_ADDITION_FAILED")

    def test_sample_lily_sister_in_law(self):
        result = self._exec("GET", "Lily", "Sister-In-Law")
        self.assertIn("Alice", result)


if __name__ == "__main__":
    unittest.main()
