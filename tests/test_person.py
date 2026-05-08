"""Tests for the Person domain model — uses stdlib unittest only."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest
from src.models.person import Gender, Person


class TestGender(unittest.TestCase):

    def test_from_string_male(self):
        self.assertEqual(Gender.from_string("Male"), Gender.MALE)

    def test_from_string_female(self):
        self.assertEqual(Gender.from_string("Female"), Gender.FEMALE)

    def test_from_string_case_insensitive_lower(self):
        self.assertEqual(Gender.from_string("male"), Gender.MALE)

    def test_from_string_case_insensitive_upper(self):
        self.assertEqual(Gender.from_string("FEMALE"), Gender.FEMALE)

    def test_from_string_invalid_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            Gender.from_string("Unknown")
        self.assertIn("Unknown gender", str(ctx.exception))


class TestPersonProperties(unittest.TestCase):

    def test_is_male_true_for_male(self):
        p = Person(name="Bob", gender=Gender.MALE)
        self.assertTrue(p.is_male)
        self.assertFalse(p.is_female)

    def test_is_female_true_for_female(self):
        p = Person(name="Alice", gender=Gender.FEMALE)
        self.assertTrue(p.is_female)
        self.assertFalse(p.is_male)

    def test_sons_returns_only_male_children(self):
        mother = Person(name="Mum", gender=Gender.FEMALE)
        son = Person(name="Son1", gender=Gender.MALE)
        daughter = Person(name="Dau1", gender=Gender.FEMALE)
        mother.children = [son, daughter]
        self.assertEqual(mother.sons, [son])

    def test_daughters_returns_only_female_children(self):
        mother = Person(name="Mum", gender=Gender.FEMALE)
        son = Person(name="Son1", gender=Gender.MALE)
        daughter = Person(name="Dau1", gender=Gender.FEMALE)
        mother.children = [son, daughter]
        self.assertEqual(mother.daughters, [daughter])

    def test_siblings_empty_when_no_mother(self):
        p = Person(name="Alice", gender=Gender.FEMALE)
        self.assertEqual(p.siblings, [])

    def test_siblings_excludes_self(self):
        mother = Person(name="Mum", gender=Gender.FEMALE)
        alice = Person(name="Alice", gender=Gender.FEMALE, mother=mother)
        bob = Person(name="Bob", gender=Gender.MALE, mother=mother)
        mother.children = [alice, bob]
        self.assertEqual(alice.siblings, [bob])
        self.assertNotIn(alice, alice.siblings)

    def test_brothers_returns_only_male_siblings(self):
        mother = Person(name="Mum", gender=Gender.FEMALE)
        alice = Person(name="Alice", gender=Gender.FEMALE, mother=mother)
        bob = Person(name="Bob", gender=Gender.MALE, mother=mother)
        carol = Person(name="Carol", gender=Gender.FEMALE, mother=mother)
        mother.children = [alice, bob, carol]
        self.assertEqual(alice.brothers, [bob])

    def test_sisters_returns_only_female_siblings(self):
        mother = Person(name="Mum", gender=Gender.FEMALE)
        alice = Person(name="Alice", gender=Gender.FEMALE, mother=mother)
        bob = Person(name="Bob", gender=Gender.MALE, mother=mother)
        carol = Person(name="Carol", gender=Gender.FEMALE, mother=mother)
        mother.children = [alice, bob, carol]
        self.assertEqual(alice.sisters, [carol])

    def test_equality_same_name(self):
        p1 = Person(name="Alice", gender=Gender.FEMALE)
        p2 = Person(name="Alice", gender=Gender.FEMALE)
        self.assertEqual(p1, p2)

    def test_inequality_different_name(self):
        p1 = Person(name="Alice", gender=Gender.FEMALE)
        p2 = Person(name="Bob", gender=Gender.MALE)
        self.assertNotEqual(p1, p2)

    def test_hash_consistent_with_name(self):
        p = Person(name="Alice", gender=Gender.FEMALE)
        self.assertEqual(hash(p), hash("Alice"))

    def test_person_usable_in_set(self):
        p1 = Person(name="Alice", gender=Gender.FEMALE)
        p2 = Person(name="Alice", gender=Gender.FEMALE)
        s = {p1, p2}
        self.assertEqual(len(s), 1)


if __name__ == "__main__":
    unittest.main()
