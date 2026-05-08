# Glynac Family Tree — Python Solution

This is my Python solution for the Family Tree coding challenge.
I tried to keep the implementation modular and easy to extend instead of writing everything in one file with large conditional blocks.

The project focuses on:

* clean separation of logic,
* maintainable relationship handling,
* and testable components.

---

## Project Structure

```text
family_tree/
├── main.py
├── README.md
├── input_files/
├── src/
│   ├── models/
│   ├── services/
│   ├── handlers/
│   └── bootstrap/
└── tests/
```

### Folder Overview

* `models/` → Core entities like `Person` and the in-memory family tree structure.
* `services/` → Relationship resolution logic.
* `handlers/` → Command parsing and execution.
* `bootstrap/` → Initial family tree setup.
* `tests/` → Unit and integration tests.

---

## Tech Used

* Python 3
* Dataclasses
* Type Hints
* unittest

No external dependencies were used.

---

## How to Run

### Run program

```bash
python3 main.py input_files/sample1.txt
```

### Run tests

```bash
python3 -m unittest discover tests/ -v
```

---

## Supported Commands

### Add Child

```text
ADD_CHILD <Mother_Name> <Child_Name> <Gender>
```

### Get Relationship

```text
GET_RELATIONSHIP <Name> <Relationship>
```

---

## Relationships Supported

* Son
* Daughter
* Siblings
* Maternal-Uncle
* Maternal-Aunt
* Paternal-Uncle
* Paternal-Aunt
* Sister-In-Law
* Brother-In-Law
* Grand-Son
* Grand-Daughter

---

## Design Approach

One thing I wanted to avoid was having large `if/elif` chains for relationships.

So each relationship is handled through a separate function and mapped using a registry dictionary inside the relationship service. This makes the logic easier to extend later.

I also separated:

* parsing,
* command handling,
* family tree operations,
* and relationship logic

into different modules so responsibilities stay isolated.

The family tree itself works as an in-memory repository where all person creation and relationship linking happens centrally.

---

## Assumptions

* Children are added only through the mother.
* Person names are unique.
* Some spouse characters do not have ancestry information in the tree.
* Results are returned in insertion order.

---

## Testing

I added unit tests for:

* person model,
* family tree operations,
* relationship resolution,
* command parsing,
* and command execution flows.

The goal was to make the core logic easy to validate independently.

---

## Future Improvements

Some things that could be improved further:

* loading initial tree from JSON instead of hardcoded bootstrap,
* persistence support using a database,
* REST API layer,
* better CLI handling,
* and graph visualization of the family tree.
