"""Tests for FamilyTree repository — stdlib unittest only."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest
from src.models.exceptions import ChildAdditionError, PersonNotFoundError
from src.models.family_tree import FamilyTree
from src.models.person import Gender


def make_simple_tree():
    """Returns a tree with mother + father already married."""
    t = FamilyTree()
    mother = t.add_person("Mum", Gender.FEMALE)
    father = t.add_person("Dad", Gender.MALE)
    t.marry(mother, father)
    return t


class TestFind(unittest.TestCase):

    def test_find_existing_person(self):
        t = make_simple_tree()
        self.assertEqual(t.find("Mum").name, "Mum")

    def test_find_missing_raises_person_not_found(self):
        t = FamilyTree()
        with self.assertRaises(PersonNotFoundError) as ctx:
            t.find("Ghost")
        self.assertEqual(ctx.exception.name, "Ghost")

    def test_find_optional_returns_none_for_missing(self):
        t = FamilyTree()
        self.assertIsNone(t.find_optional("Nobody"))

    def test_find_optional_returns_person_when_exists(self):
        t = make_simple_tree()
        self.assertIsNotNone(t.find_optional("Mum"))

    def test_exists_true_for_present(self):
        t = make_simple_tree()
        self.assertTrue(t.exists("Mum"))

    def test_exists_false_for_absent(self):
        t = FamilyTree()
        self.assertFalse(t.exists("Ghost"))


class TestAddChild(unittest.TestCase):

    def test_add_child_returns_new_person(self):
        t = make_simple_tree()
        child = t.add_child("Mum", "Alice", Gender.FEMALE)
        self.assertEqual(child.name, "Alice")
        self.assertEqual(child.gender, Gender.FEMALE)

    def test_child_links_to_mother(self):
        t = make_simple_tree()
        child = t.add_child("Mum", "Alice", Gender.FEMALE)
        self.assertEqual(child.mother.name, "Mum")

    def test_child_links_to_father_via_mothers_spouse(self):
        t = make_simple_tree()
        child = t.add_child("Mum", "Alice", Gender.FEMALE)
        self.assertEqual(child.father.name, "Dad")

    def test_child_appears_in_mothers_children_list(self):
        t = make_simple_tree()
        t.add_child("Mum", "Alice", Gender.FEMALE)
        names = [c.name for c in t.find("Mum").children]
        self.assertIn("Alice", names)

    def test_child_appears_in_fathers_children_list(self):
        t = make_simple_tree()
        t.add_child("Mum", "Alice", Gender.FEMALE)
        names = [c.name for c in t.find("Dad").children]
        self.assertIn("Alice", names)

    def test_add_child_to_nonexistent_mother_raises(self):
        t = FamilyTree()
        with self.assertRaises(PersonNotFoundError):
            t.add_child("Ghost", "Alice", Gender.FEMALE)

    def test_add_child_to_male_raises_child_addition_error(self):
        t = make_simple_tree()
        with self.assertRaises(ChildAdditionError) as ctx:
            t.add_child("Dad", "Alice", Gender.FEMALE)
        self.assertIn("male", str(ctx.exception).lower())

    def test_add_duplicate_name_raises_child_addition_error(self):
        t = make_simple_tree()
        t.add_child("Mum", "Alice", Gender.FEMALE)
        with self.assertRaises(ChildAdditionError) as ctx:
            t.add_child("Mum", "Alice", Gender.MALE)
        self.assertIn("already exists", str(ctx.exception))

    def test_children_preserve_insertion_order(self):
        t = make_simple_tree()
        t.add_child("Mum", "First", Gender.FEMALE)
        t.add_child("Mum", "Second", Gender.MALE)
        t.add_child("Mum", "Third", Gender.FEMALE)
        names = [c.name for c in t.find("Mum").children]
        self.assertEqual(names, ["First", "Second", "Third"])

    def test_child_with_no_father(self):
        """Single-parent: mother has no spouse."""
        t = FamilyTree()
        t.add_person("SingleMum", Gender.FEMALE)
        child = t.add_child("SingleMum", "Kid", Gender.MALE)
        self.assertIsNone(child.father)
        self.assertEqual(child.mother.name, "SingleMum")

    def test_size_increases_after_add(self):
        t = make_simple_tree()
        before = t.size()
        t.add_child("Mum", "Alice", Gender.FEMALE)
        self.assertEqual(t.size(), before + 1)


class TestMarry(unittest.TestCase):

    def test_marry_links_bidirectionally(self):
        t = FamilyTree()
        a = t.add_person("A", Gender.FEMALE)
        b = t.add_person("B", Gender.MALE)
        t.marry(a, b)
        self.assertEqual(a.spouse.name, "B")
        self.assertEqual(b.spouse.name, "A")


if __name__ == "__main__":
    unittest.main()
