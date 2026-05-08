# Glynac Family Tree — Python Solution

A clean, production-grade implementation of the King Arthur Family Tree coding challenge, written in Python using SOLID principles, OOP design patterns, and full test coverage.

---

## Project Structure

```
family_tree/
├── main.py                        # Entry point — wires everything together
├── README.md
├── input_files/
│   ├── sample1.txt                # Spec sample: add Minerva, query relationships
│   ├── sample2.txt                # Error cases: person not found, male mother
│   └── sample3.txt                # Full relationship query suite
├── src/
│   ├── models/
│   │   ├── person.py              # Person dataclass + Gender enum (core domain)
│   │   ├── family_tree.py         # In-memory repository (find, add_child, marry)
│   │   └── exceptions.py          # Domain exception hierarchy
│   ├── services/
│   │   └── relationship_service.py  # Strategy-pattern relationship resolver
│   ├── handlers/
│   │   ├── commands.py            # Typed command value objects (AddChild, GetRelationship)
│   │   ├── command_parser.py      # Parses raw text lines → Command objects
│   │   └── command_handler.py     # Dispatches commands, formats output strings
│   └── bootstrap/
│       └── seed.py                # Builds the initial King Arthur family tree
└── tests/
    ├── test_person.py             # Unit tests: Person model, Gender enum
    ├── test_family_tree.py        # Unit tests: FamilyTree repository
    ├── test_relationship_service.py  # Integration tests: all relationships + spec samples
    ├── test_command_parser.py     # Unit tests: parsing, error cases, file reading
    └── test_command_handler.py    # Integration tests: end-to-end command execution
```

---

## Setup & Usage

**Requirements:** Python 3.10+ (uses standard library only — no dependencies to install)

### Run with an input file

```bash
python3 main.py input_files/sample1.txt
```

### Run all tests

```bash
python3 -m unittest discover tests/ -v
```

---

## Input Format

```
ADD_CHILD  <Mother's-Name>  <Child's-Name>  <Gender>
GET_RELATIONSHIP  <Name>  <Relationship>
```

Blank lines and lines starting with `#` are treated as comments and ignored.

### Output

| Command | Result |
|---|---|
| ADD_CHILD (success) | `CHILD_ADDED` |
| ADD_CHILD (mother not found) | `PERSON_NOT_FOUND` |
| ADD_CHILD (mother is male) | `CHILD_ADDITION_FAILED` |
| GET_RELATIONSHIP (found) | `Name1 Name2 ... NameN` (insertion order) |
| GET_RELATIONSHIP (empty) | `NONE` |
| GET_RELATIONSHIP (not found) | `PERSON_NOT_FOUND` |

---

## Supported Relationships

| Relationship | Definition |
|---|---|
| `Son` | Male children |
| `Daughter` | Female children |
| `Siblings` | All siblings (same mother), excluding self |
| `Paternal-Uncle` | Father's brothers |
| `Maternal-Uncle` | Mother's brothers |
| `Paternal-Aunt` | Father's sisters |
| `Maternal-Aunt` | Mother's sisters |
| `Sister-In-Law` | Spouse's sisters + wives of siblings |
| `Brother-In-Law` | Spouse's brothers + husbands of siblings |
| `Grand-Son` | Male grandchildren |
| `Grand-Daughter` | Female grandchildren |

---

## Design Decisions

### Strategy Pattern for Relationships (`relationship_service.py`)
Each relationship is a plain function `(Person) -> List[Person]`. A registry dict maps string names to those functions. **Adding a new relationship = one function + one line in the registry.** Zero if/elif chains anywhere.

### Repository Pattern (`family_tree.py`)
All person lookup and mutation is centralised. No code outside this class creates or mutates `Person` objects directly. Swap to a DB later by only changing this file.

### Command Pattern (`commands.py`, `command_handler.py`)
Raw input lines are parsed into immutable, typed command objects (`AddChildCommand`, `GetRelationshipCommand`). The handler dispatches on type — no string matching in business logic.

### Domain Exception Hierarchy (`exceptions.py`)
`PersonNotFoundError`, `ChildAdditionError`, `UnknownRelationshipError` extend a common `FamilyTreeError` base. Callers can catch precisely the error they care about.

### Bootstrap Isolation (`seed.py`)
All hard-coded initial family data lives in one place. Tests import it directly to get a known starting state. Swapping to a JSON or DB seed only touches this file.

---

## Assumptions

- Children are added exclusively through their mother (per spec).
- Names are unique across the entire family tree.
- Spouses who "marry in" (e.g. Flora, Harry, Malfoy) have no known ancestry — their `mother`/`father` are `None`.
- Victoire is modelled as a single parent (no spouse shown in the diagram).
- Remus hangs off Victoire, not Ted (per diagram reading).
- Results are returned in insertion order (the order people were added to the tree).

---

## Extending the Solution

To add a new relationship (e.g. `Grand-Uncle`):

1. Write a pure function in `src/services/relationship_service.py`:
   ```python
   def _grand_uncle(person: Person) -> List[Person]:
       if person.mother is None:
           return []
       return _maternal_uncle(person.mother) + _paternal_uncle(person.mother)
   ```
2. Register it:
   ```python
   RELATIONSHIP_REGISTRY["Grand-Uncle"] = _grand_uncle
   ```

That's it. No other file changes needed.
