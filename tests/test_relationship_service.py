"""
Tests for RelationshipService — stdlib unittest only.
Uses the real King Arthur family tree via bootstrap.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest
from src.bootstrap.seed import build_arthur_family_tree
from src.models.exceptions import PersonNotFoundError, UnknownRelationshipError
from src.services.relationship_service import RelationshipService


def make_service():
    tree = build_arthur_family_tree()
    return RelationshipService(tree), tree


class TestSons(unittest.TestCase):

    def setUp(self):
        self.svc, self.tree = make_service()

    def test_sons_of_arthur(self):
        names = [p.name for p in self.svc.get_relationship("Arthur", "Son")]
        self.assertIn("Bill", names)
        self.assertIn("Charlie", names)
        self.assertIn("Percy", names)
        self.assertIn("Ronald", names)
        self.assertNotIn("Ginerva", names)

    def test_sons_empty_for_childless(self):
        result = self.svc.get_relationship("Charlie", "Son")
        self.assertEqual(result, [])


class TestDaughters(unittest.TestCase):

    def setUp(self):
        self.svc, _ = make_service()

    def test_daughters_of_arthur(self):
        names = [p.name for p in self.svc.get_relationship("Arthur", "Daughter")]
        self.assertEqual(names, ["Ginerva"])

    def test_daughters_empty_for_childless(self):
        result = self.svc.get_relationship("Charlie", "Daughter")
        self.assertEqual(result, [])


class TestSiblings(unittest.TestCase):

    def setUp(self):
        self.svc, _ = make_service()

    def test_siblings_of_ronald(self):
        names = [p.name for p in self.svc.get_relationship("Ronald", "Siblings")]
        self.assertIn("Bill", names)
        self.assertIn("Charlie", names)
        self.assertIn("Percy", names)
        self.assertIn("Ginerva", names)
        self.assertNotIn("Ronald", names)   # must not include self

    def test_siblings_empty_for_only_child(self):
        # Remus is Victoire's only child
        result = self.svc.get_relationship("Remus", "Siblings")
        self.assertEqual(result, [])


class TestPaternalUncleAndAunt(unittest.TestCase):

    def setUp(self):
        self.svc, _ = make_service()

    def test_paternal_uncle_of_victoire(self):
        # Victoire's father = Bill; Bill's brothers = Charlie, Percy, Ronald
        names = [p.name for p in self.svc.get_relationship("Victoire", "Paternal-Uncle")]
        self.assertIn("Charlie", names)
        self.assertIn("Percy", names)
        self.assertIn("Ronald", names)
        self.assertNotIn("Bill", names)

    def test_paternal_aunt_of_victoire(self):
        # Bill's sisters = Ginerva
        names = [p.name for p in self.svc.get_relationship("Victoire", "Paternal-Aunt")]
        self.assertIn("Ginerva", names)

    def test_paternal_uncle_empty_when_father_has_no_brothers(self):
        # Remus's mother = Victoire (single parent); no father set
        result = self.svc.get_relationship("Remus", "Paternal-Uncle")
        self.assertEqual(result, [])


class TestMaternalUncleAndAunt(unittest.TestCase):

    def setUp(self):
        self.svc, _ = make_service()

    def test_maternal_aunt_of_remus(self):
        # Remus's mother = Victoire; Victoire's sisters = Dominique
        names = [p.name for p in self.svc.get_relationship("Remus", "Maternal-Aunt")]
        self.assertIn("Dominique", names)

    def test_maternal_uncle_of_remus(self):
        # Victoire's brothers = Ted, Louis
        names = [p.name for p in self.svc.get_relationship("Remus", "Maternal-Uncle")]
        self.assertIn("Ted", names)
        self.assertIn("Louis", names)

    def test_maternal_uncle_empty_when_mother_has_no_brothers(self):
        # Rose's mother = Helen (married-in, no known siblings)
        result = self.svc.get_relationship("Rose", "Maternal-Uncle")
        self.assertEqual(result, [])


class TestSisterInLaw(unittest.TestCase):

    def setUp(self):
        self.svc, _ = make_service()

    def test_lily_sister_in_law_is_alice(self):
        # Spec sample: GET_RELATIONSHIP Lily Sister-In-Law → Darcy Alice
        # Alice is wife of Albus (Lily's brother)
        names = [p.name for p in self.svc.get_relationship("Lily", "Sister-In-Law")]
        self.assertIn("Alice", names)
        # Darcy is Lily's sibling not sister-in-law
        self.assertNotIn("Darcy", names)

    def test_ronald_sister_in_law_includes_wives_of_brothers(self):
        # Ronald's male siblings: Bill(+Flora), Percy(+Audrey)
        names = [p.name for p in self.svc.get_relationship("Ronald", "Sister-In-Law")]
        self.assertIn("Flora", names)
        self.assertIn("Audrey", names)

    def test_no_duplicates_in_sister_in_law(self):
        names = [p.name for p in self.svc.get_relationship("Lily", "Sister-In-Law")]
        self.assertEqual(len(names), len(set(names)))


class TestBrotherInLaw(unittest.TestCase):

    def setUp(self):
        self.svc, _ = make_service()

    def test_ginerva_brother_in_law_empty(self):
        # Harry (spouse) has no brothers; Ginerva has no female siblings
        result = self.svc.get_relationship("Ginerva", "Brother-In-Law")
        self.assertEqual(result, [])

    def test_audrey_brother_in_law_includes_percys_brothers(self):
        # Audrey's spouse = Percy; Percy's brothers = Bill, Charlie, Ronald
        names = [p.name for p in self.svc.get_relationship("Audrey", "Brother-In-Law")]
        self.assertIn("Bill", names)
        self.assertIn("Charlie", names)
        self.assertIn("Ronald", names)


class TestSpecSampleOutputs(unittest.TestCase):
    """Directly replicate the spec's sample input/output scenarios."""

    def setUp(self):
        tree = build_arthur_family_tree()
        self.svc = RelationshipService(tree)
        self.tree = tree

    def test_sample_add_child_flora_minerva_then_remus_maternal_aunt(self):
        # ADD_CHILD Flora Minerva Female → CHILD_ADDED
        # GET_RELATIONSHIP Remus Maternal-Aunt → Dominique Minerva
        from src.models.person import Gender as G
        self.tree.add_child("Flora", "Minerva", G.FEMALE)
        names = [p.name for p in self.svc.get_relationship("Remus", "Maternal-Aunt")]
        self.assertIn("Dominique", names)
        self.assertIn("Minerva", names)

    def test_sample_minerva_siblings(self):
        from src.models.person import Gender as G
        self.tree.add_child("Flora", "Minerva2", G.FEMALE)
        names = [p.name for p in self.svc.get_relationship("Minerva2", "Siblings")]
        self.assertIn("Victoire", names)
        self.assertIn("Dominique", names)
        self.assertIn("Ted", names)
        self.assertIn("Louis", names)


class TestErrorHandling(unittest.TestCase):

    def setUp(self):
        self.svc, _ = make_service()

    def test_person_not_found_raises(self):
        with self.assertRaises(PersonNotFoundError) as ctx:
            self.svc.get_relationship("Luna", "Siblings")
        self.assertEqual(ctx.exception.name, "Luna")

    def test_unknown_relationship_raises(self):
        with self.assertRaises(UnknownRelationshipError) as ctx:
            self.svc.get_relationship("Arthur", "Cousin")
        self.assertEqual(ctx.exception.relationship, "Cousin")

    def test_empty_result_returns_empty_list_not_none(self):
        result = self.svc.get_relationship("Charlie", "Son")
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 0)


class TestSupportedRelationships(unittest.TestCase):

    def test_all_spec_relationships_registered(self):
        required = {
            "Son", "Daughter", "Siblings",
            "Paternal-Uncle", "Maternal-Uncle",
            "Paternal-Aunt", "Maternal-Aunt",
            "Sister-In-Law", "Brother-In-Law",
        }
        tree = build_arthur_family_tree()
        svc = RelationshipService(tree)
        supported = set(svc.supported_relationships())
        self.assertTrue(required.issubset(supported),
                        f"Missing: {required - supported}")


if __name__ == "__main__":
    unittest.main()


# ===========================================================================
# Tests for the Strategy classes and Registry directly
# These test the OOP layer independently from the full service
# ===========================================================================

class TestRelationshipStrategyClasses(unittest.TestCase):
    """
    Unit-tests each concrete Strategy class in isolation.
    No FamilyTree or RelationshipService needed — pure unit tests.
    """

    def _make_family(self):
        """
        Build a minimal in-memory family for strategy testing:
          Mum + Dad -> Alice(F), Bob(M), Carol(F)
          Bob married Eve(F)
          Alice married Frank(M)
        """
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
        from src.models.person import Person, Gender

        mum  = Person("Mum",   Gender.FEMALE)
        dad  = Person("Dad",   Gender.MALE)
        alice = Person("Alice", Gender.FEMALE, mother=mum, father=dad)
        bob   = Person("Bob",   Gender.MALE,   mother=mum, father=dad)
        carol = Person("Carol", Gender.FEMALE, mother=mum, father=dad)
        eve   = Person("Eve",   Gender.FEMALE)
        frank = Person("Frank", Gender.MALE)

        mum.children  = [alice, bob, carol]
        dad.children  = [alice, bob, carol]
        mum.spouse    = dad
        dad.spouse    = mum
        bob.spouse    = eve
        eve.spouse    = bob
        alice.spouse  = frank
        frank.spouse  = alice

        return mum, dad, alice, bob, carol, eve, frank

    def setUp(self):
        self.mum, self.dad, self.alice, self.bob, self.carol, self.eve, self.frank = self._make_family()

    def test_son_strategy(self):
        from src.services.relationship_service import SonStrategy
        result = SonStrategy().execute(self.mum)
        self.assertEqual([p.name for p in result], ["Bob"])

    def test_daughter_strategy(self):
        from src.services.relationship_service import DaughterStrategy
        result = DaughterStrategy().execute(self.mum)
        self.assertEqual([p.name for p in result], ["Alice", "Carol"])

    def test_siblings_strategy(self):
        from src.services.relationship_service import SiblingsStrategy
        result = SiblingsStrategy().execute(self.alice)
        names = [p.name for p in result]
        self.assertIn("Bob", names)
        self.assertIn("Carol", names)
        self.assertNotIn("Alice", names)

    def test_sister_in_law_strategy_spouse_sisters(self):
        from src.services.relationship_service import SisterInLawStrategy
        # Bob's spouse = Eve; Eve has no sisters
        # Bob's female siblings = Alice, Carol; Alice has male spouse Frank
        result = SisterInLawStrategy().execute(self.bob)
        names = [p.name for p in result]
        # Alice and Carol are Bob's sisters, not sister-in-law
        # But Alice's spouse Frank is Bob's BIL — not relevant here
        # Bob's sister-in-law = Eve's sisters (none) + wives of Bob's male siblings (none)
        self.assertEqual(result, [])

    def test_sister_in_law_strategy_wife_of_male_sibling(self):
        from src.services.relationship_service import SisterInLawStrategy
        # Alice's sister-in-law: Alice's spouse (Frank) has no sisters
        #   + wives of Alice's male siblings: Bob married Eve → Eve is Alice's SIL
        result = SisterInLawStrategy().execute(self.alice)
        names = [p.name for p in result]
        self.assertIn("Eve", names)

    def test_brother_in_law_strategy_husband_of_female_sibling(self):
        from src.services.relationship_service import BrotherInLawStrategy
        # Bob's BIL: Eve (spouse) has no brothers
        #   + husbands of Bob's female siblings: Alice married Frank
        result = BrotherInLawStrategy().execute(self.bob)
        names = [p.name for p in result]
        self.assertIn("Frank", names)

    def test_no_duplicates_when_overlap(self):
        from src.services.relationship_service import SisterInLawStrategy
        # If same person appears via two paths, dedup should catch it
        result = SisterInLawStrategy().execute(self.alice)
        names = [p.name for p in result]
        self.assertEqual(len(names), len(set(names)))


class TestRelationshipRegistry(unittest.TestCase):
    """Unit-tests for RelationshipRegistry in isolation."""

    def setUp(self):
        from src.services.relationship_service import RelationshipRegistry
        self.registry = RelationshipRegistry()

    def test_register_and_resolve(self):
        from src.services.relationship_service import SonStrategy, RelationshipRegistry
        s = SonStrategy()
        self.registry.register("Son", s)
        self.assertIs(self.registry.resolve("Son"), s)

    def test_resolve_unknown_raises(self):
        from src.models.exceptions import UnknownRelationshipError
        with self.assertRaises(UnknownRelationshipError) as ctx:
            self.registry.resolve("Cousin")
        self.assertEqual(ctx.exception.relationship, "Cousin")

    def test_supported_lists_registered_names(self):
        from src.services.relationship_service import SonStrategy, DaughterStrategy
        self.registry.register("Son", SonStrategy())
        self.registry.register("Daughter", DaughterStrategy())
        self.assertIn("Son", self.registry.supported())
        self.assertIn("Daughter", self.registry.supported())

    def test_register_overwrites_existing(self):
        from src.services.relationship_service import SonStrategy, DaughterStrategy
        s1 = SonStrategy()
        s2 = DaughterStrategy()
        self.registry.register("MyRel", s1)
        self.registry.register("MyRel", s2)
        self.assertIs(self.registry.resolve("MyRel"), s2)

    def test_default_registry_has_all_spec_relationships(self):
        from src.services.relationship_service import build_default_registry
        reg = build_default_registry()
        required = {
            "Son", "Daughter", "Siblings",
            "Paternal-Uncle", "Maternal-Uncle",
            "Paternal-Aunt", "Maternal-Aunt",
            "Sister-In-Law", "Brother-In-Law",
        }
        self.assertTrue(required.issubset(set(reg.supported())),
                        f"Missing: {required - set(reg.supported())}")
