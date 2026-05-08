"""
Bootstrap — constructs the King Arthur family tree from the spec.

This module is the *only* place that hard-codes the initial family data.
Keeping it isolated means:
  - The rest of the app is data-agnostic
  - Tests can call this to get a known starting state
  - Swapping to a DB or JSON seed file only touches this module

Family tree (from the spec diagram):
  King Arthur + Queen Margaret
    ├── Bill (M) + Flora (F)
    │     ├── Victoire (F)
    │     ├── Ted (M)  ← Ted's child: Remus (M)
    │     ├── Dominique (F)
    │     └── Louis (M)
    │         └── Remus (M)    ← actually child of Victoire? 
    │   Note: From diagram Remus is child of Victoire (Bill+Flora's daughter)
    │         Victoire has no spouse listed; Remus hangs off Victoire.
    │         We model mother=Victoire as a single-parent branch.
    ├── Charlie (M)  — no spouse, no children
    ├── Percy (M) + Audrey (F)
    │     ├── Molly (F)
    │     └── Lucy (F)
    ├── Ronald (M) + Helen (F)       [Ronald also called Ron in tree root but Ron is a grandchild]
    │     ├── Malfoy (M) + Rose (F)  — Malfoy married into family; children: Draco(M), Aster(F)
    │     ├── Rose (F)  ← Rose is Ronald's daughter, NOT Malfoy's wife — careful!
    │     └── Hugo (M)
    │   Sub-branch: Malfoy+Rose have Draco(M) and Aster(F)
    └── Ginerva (F) + Harry (M)
          ├── Darcy (F)
          ├── James (M)
          ├── Alice (F) + Albus (M)
          │     ├── William (M)  — actually Ron+Ginny's son in canon but per diagram:
          │     ├── Ron (M)      ← grandchild via Alice (female)
          │     └── Ginny (F)
          └── Lily (F)

Reading the diagram carefully:
  - Remus is child of Victoire (single parent in tree, no spouse shown)
  - Draco + Aster are children of Rose (Ronald's daughter) who married Malfoy
  - William, Ron, Ginny are children of Alice (Ginerva's daughter) who married Albus

Assumption: spouses who "marry in" (Flora, Audrey, Helen, Harry, Malfoy, Albus)
are added as persons but their own ancestry is unknown — mother/father = None.
"""

from src.models.family_tree import FamilyTree
from src.models.person import Gender


def build_arthur_family_tree() -> FamilyTree:
    """
    Initialise and return the complete King Arthur family tree.

    Returns:
        A fully populated FamilyTree instance ready for commands.
    """
    tree = FamilyTree()
    _add = tree.add_person
    _marry = tree.marry

    # ── Generation 0 ─────────────────────────────────────────────────
    arthur = _add("Arthur", Gender.MALE)
    margaret = _add("Margaret", Gender.FEMALE)
    _marry(arthur, margaret)

    # ── Generation 1 (Arthur & Margaret's children) ──────────────────
    bill = _add("Bill", Gender.MALE, mother=margaret, father=arthur)
    margaret.children.extend([bill])
    arthur.children.extend([bill])

    flora = _add("Flora", Gender.FEMALE)
    _marry(bill, flora)

    charlie = _add("Charlie", Gender.MALE, mother=margaret, father=arthur)
    margaret.children.append(charlie)
    arthur.children.append(charlie)

    percy = _add("Percy", Gender.MALE, mother=margaret, father=arthur)
    margaret.children.append(percy)
    arthur.children.append(percy)

    audrey = _add("Audrey", Gender.FEMALE)
    _marry(percy, audrey)

    ronald = _add("Ronald", Gender.MALE, mother=margaret, father=arthur)
    margaret.children.append(ronald)
    arthur.children.append(ronald)

    helen = _add("Helen", Gender.FEMALE)
    _marry(ronald, helen)

    ginerva = _add("Ginerva", Gender.FEMALE, mother=margaret, father=arthur)
    margaret.children.append(ginerva)
    arthur.children.append(ginerva)

    harry = _add("Harry", Gender.MALE)
    _marry(ginerva, harry)

    # ── Generation 2 — Bill & Flora ──────────────────────────────────
    victoire = _add("Victoire", Gender.FEMALE, mother=flora, father=bill)
    dominique = _add("Dominique", Gender.FEMALE, mother=flora, father=bill)
    ted = _add("Ted", Gender.MALE, mother=flora, father=bill)
    louis = _add("Louis", Gender.MALE, mother=flora, father=bill)
    flora.children.extend([victoire, dominique, ted, louis])
    bill.children.extend([victoire, dominique, ted, louis])

    # ── Generation 3 — Victoire (single parent in diagram) ───────────
    remus = _add("Remus", Gender.MALE, mother=victoire)
    victoire.children.append(remus)

    # ── Generation 2 — Percy & Audrey ────────────────────────────────
    molly = _add("Molly", Gender.FEMALE, mother=audrey, father=percy)
    lucy = _add("Lucy", Gender.FEMALE, mother=audrey, father=percy)
    audrey.children.extend([molly, lucy])
    percy.children.extend([molly, lucy])

    # ── Generation 2 — Ronald & Helen ────────────────────────────────
    rose = _add("Rose", Gender.FEMALE, mother=helen, father=ronald)
    hugo = _add("Hugo", Gender.MALE, mother=helen, father=ronald)
    helen.children.extend([rose, hugo])
    ronald.children.extend([rose, hugo])

    malfoy = _add("Malfoy", Gender.MALE)
    _marry(rose, malfoy)

    # ── Generation 3 — Rose & Malfoy ─────────────────────────────────
    draco = _add("Draco", Gender.MALE, mother=rose, father=malfoy)
    aster = _add("Aster", Gender.FEMALE, mother=rose, father=malfoy)
    rose.children.extend([draco, aster])
    malfoy.children.extend([draco, aster])

    # ── Generation 2 — Ginerva & Harry ───────────────────────────────
    james = _add("James", Gender.MALE, mother=ginerva, father=harry)
    albus_child = _add("Albus", Gender.MALE, mother=ginerva, father=harry)
    lily = _add("Lily", Gender.FEMALE, mother=ginerva, father=harry)
    darcy = _add("Darcy", Gender.FEMALE, mother=ginerva, father=harry)
    ginerva.children.extend([darcy, james, albus_child, lily])
    harry.children.extend([darcy, james, albus_child, lily])

    alice = _add("Alice", Gender.FEMALE)
    _marry(albus_child, alice)

    # ── Generation 3 — Alice & Albus ─────────────────────────────────
    william = _add("William", Gender.MALE, mother=alice, father=albus_child)
    ron = _add("Ron", Gender.MALE, mother=alice, father=albus_child)
    ginny = _add("Ginny", Gender.FEMALE, mother=alice, father=albus_child)
    alice.children.extend([william, ron, ginny])
    albus_child.children.extend([william, ron, ginny])

    return tree
