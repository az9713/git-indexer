# Developer Guide

> Everything you need to understand, modify, and extend Capability Index.

This guide assumes you have programming experience (C, C++, Java, etc.) but may be new to Python and modern web/full-stack development patterns.

---

## Table of Contents

1. [Development Environment Setup](#development-environment-setup)
2. [Python Primer for Traditional Developers](#python-primer-for-traditional-developers)
3. [Project Structure Explained](#project-structure-explained)
4. [Code Walkthrough](#code-walkthrough)
5. [Common Development Tasks](#common-development-tasks)
6. [Adding New Features](#adding-new-features)
7. [Testing](#testing)
8. [Debugging](#debugging)
9. [Contributing](#contributing)

---

## Development Environment Setup

### Step 1: Install Python 3.10+

**Windows:**
1. Download from https://www.python.org/downloads/
2. Run installer
3. **IMPORTANT:** Check "Add Python to PATH"
4. Verify: `python --version`

**Mac:**
```bash
brew install python@3.11
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv
```

### Step 2: Clone the Repository

```bash
git clone https://github.com/your-username/capability-index.git
cd capability-index
```

### Step 3: Create Virtual Environment (Recommended)

A virtual environment isolates this project's dependencies from your system Python.

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# You should see (venv) in your prompt
```

### Step 4: Verify Setup

```bash
python src/db/init_db.py
python src/indexer/indexer.py stats
```

### Step 5: Set Up API Keys

```bash
cp .env.example .env
# Edit .env and add your API keys
```

### Step 6: Choose an Editor

Recommended editors for Python development:

| Editor | Best For | Setup |
|--------|----------|-------|
| **VS Code** | Most developers | Install Python extension |
| **PyCharm** | Full IDE experience | Community edition is free |
| **Vim/Neovim** | Terminal enthusiasts | Install python-lsp |

**VS Code recommended extensions:**
- Python (Microsoft)
- Pylance
- Python Debugger

---

## Python Primer for Traditional Developers

### Key Differences from C/C++/Java

| Concept | C/C++/Java | Python |
|---------|------------|--------|
| Compilation | Compile before run | Interpreted (run directly) |
| Types | Static typing | Dynamic typing (optional hints) |
| Braces | `{ }` for blocks | Indentation (spaces) |
| Semicolons | Required | Not used |
| Main function | `main()` required | `if __name__ == "__main__":` |
| Memory | Manual/GC | Garbage collected |
| Imports | `#include` / `import` | `import` / `from x import y` |

### Python Syntax Quick Reference

#### Variables and Types

```python
# No type declarations needed (but type hints are optional)
name = "capability-index"    # str
count = 42                   # int
price = 19.99                # float
active = True                # bool
items = ["a", "b", "c"]      # list (like ArrayList)
config = {"key": "value"}    # dict (like HashMap)

# With type hints (optional but recommended)
name: str = "capability-index"
count: int = 42
items: list[str] = ["a", "b", "c"]
config: dict[str, str] = {"key": "value"}
```

#### Functions

```python
# C/Java:
# int add(int a, int b) { return a + b; }

# Python:
def add(a, b):
    return a + b

# With type hints:
def add(a: int, b: int) -> int:
    return a + b

# Default arguments:
def greet(name: str, greeting: str = "Hello") -> str:
    return f"{greeting}, {name}!"
```

#### Classes

```python
# C++/Java:
# class Person {
#     private String name;
#     public Person(String name) { this.name = name; }
#     public String getName() { return name; }
# }

# Python:
class Person:
    def __init__(self, name: str):
        self.name = name  # All attributes are public by default

    def get_name(self) -> str:
        return self.name

# Usage:
person = Person("Alice")  # No 'new' keyword
print(person.name)        # Direct access
```

#### Dataclasses (Like Structs)

```python
from dataclasses import dataclass

# Instead of writing a full class:
@dataclass
class RepoData:
    github_id: int
    full_name: str
    stars: int
    description: str | None = None  # Optional field

# Usage:
repo = RepoData(github_id=123, full_name="owner/repo", stars=100)
print(repo.full_name)  # "owner/repo"
```

#### Control Flow

```python
# If statements (note: no parentheses required)
if count > 10:
    print("Large")
elif count > 5:
    print("Medium")
else:
    print("Small")

# For loops
for item in items:
    print(item)

for i in range(10):  # 0 to 9
    print(i)

# List comprehension (Python specialty)
squares = [x * x for x in range(10)]  # [0, 1, 4, 9, 16, ...]

# Dictionary comprehension
doubled = {k: v * 2 for k, v in config.items()}
```

#### Error Handling

```python
# C++/Java: try { } catch (Exception e) { }

# Python:
try:
    result = risky_operation()
except ValueError as e:
    print(f"Value error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
finally:
    cleanup()
```

#### String Formatting

```python
name = "Alice"
count = 42

# f-strings (Python 3.6+, preferred)
message = f"Hello, {name}! You have {count} items."

# .format() method (older style)
message = "Hello, {}! You have {} items.".format(name, count)
```

#### File I/O

```python
# Reading a file
with open("file.txt", "r") as f:
    content = f.read()

# Writing a file
with open("file.txt", "w") as f:
    f.write("Hello, world!")

# The 'with' statement automatically closes the file
```

#### None vs NULL

```python
# Python uses None instead of null/NULL
value = None

if value is None:
    print("No value")

# Type hint for optional values:
def find_repo(name: str) -> RepoData | None:
    # Returns RepoData or None
    pass
```

### Python Module System

```python
# File: mymodule.py
def my_function():
    return "Hello"

class MyClass:
    pass

# File: main.py
# Import entire module
import mymodule
mymodule.my_function()

# Import specific items
from mymodule import my_function, MyClass
my_function()

# Import with alias
import mymodule as mm
mm.my_function()
```

---

## Project Structure Explained

```
capability-index/
│
├── README.md              # Project overview (user-facing)
├── CLAUDE.md              # AI assistant instructions
├── .env.example           # API key template
├── .env                   # Your API keys (gitignored)
│
├── src/                   # Source code
│   │
│   ├── db/                # Database layer
│   │   ├── schema.sql     # SQL table definitions
│   │   ├── init_db.py     # Initialize DB + seed taxonomy
│   │   └── capability_index.db  # SQLite database (generated)
│   │
│   └── indexer/           # Indexing pipeline
│       ├── __init__.py    # Module exports
│       ├── github_client.py      # GitHub API wrapper
│       ├── domain_extractor.py   # Rule-based domain extraction
│       ├── semantic_extractor.py # LLM-based extraction
│       └── indexer.py            # CLI orchestrator
│
├── data/                  # Data files
│   └── sample_repos.txt   # Example repo list
│
└── docs/                  # Documentation
    ├── plans/             # Design documents
    ├── PROJECT_IDEAS.md   # Product concept evolution
    └── *.md               # User and developer guides
```

### Key Files Explained

#### `src/db/schema.sql`

Defines the database structure. Think of it like header files defining data structures.

```sql
-- Core table: stores repository information
CREATE TABLE repos (
    id INTEGER PRIMARY KEY,  -- Auto-incrementing ID
    full_name TEXT UNIQUE,   -- "owner/repo"
    stars INTEGER,           -- GitHub stars
    ...
);

-- Many-to-many relationship table
CREATE TABLE repo_technical_tags (
    repo_id INTEGER,         -- Foreign key to repos
    domain_slug TEXT,        -- Foreign key to technical_domains
    confidence REAL,         -- 0.0 to 1.0
    PRIMARY KEY (repo_id, domain_slug)
);
```

#### `src/db/init_db.py`

Initializes the database and seeds the taxonomy. Run once to set up.

```python
# Key sections:
TECHNICAL_DOMAINS = [
    ("cli-terminal", "CLI & Terminal", None, 0, "..."),
    ("cli-terminal/argument-parsing", "...", "cli-terminal", 1, "..."),
    ...
]

def init_database(reset: bool = False):
    # Creates tables from schema.sql
    # Inserts taxonomy data
```

#### `src/indexer/github_client.py`

Wraps the GitHub REST API. Makes HTTP requests, handles rate limiting.

```python
class GitHubClient:
    def get_repo(self, owner: str, name: str) -> RepoData:
        # Fetches repo metadata from GitHub API

    def get_readme(self, owner: str, name: str) -> str | None:
        # Fetches README content
```

#### `src/indexer/domain_extractor.py`

Maps repositories to taxonomy domains using rules.

```python
# Mapping tables
TOPIC_TO_TECHNICAL = {
    "cli": "cli-terminal",
    "llm": "ai-ml/llm-orchestration",
    ...
}

class DomainExtractor:
    def extract(self, full_name, topics, description, language):
        # Returns (technical_domains, vertical_domains)
```

#### `src/indexer/semantic_extractor.py`

Uses LLM (Claude or GPT) to extract capabilities.

```python
class SemanticExtractor:
    def __init__(self, provider: str = "anthropic"):
        # Sets up API credentials

    def extract(self, repo_name, description, readme, file_tree):
        # Sends prompt to LLM
        # Parses JSON response
        # Returns SemanticExtraction
```

#### `src/indexer/indexer.py`

Main orchestrator and CLI interface.

```python
class RepoIndexer:
    def index_repo(self, owner, name, skip_semantic=False):
        # 1. Fetch from GitHub
        # 2. Extract domains (Layer 1)
        # 3. Extract semantics (Layer 2)
        # 4. Save to database

def main():
    # argparse CLI handling
```

---

## Code Walkthrough

### How Indexing Works

```
User runs: python indexer.py index Textualize/rich

┌─────────────────────────────────────────────────────────────┐
│ 1. CLI Parsing (indexer.py:main)                            │
│    - Parse command and arguments                            │
│    - Create RepoIndexer instance                            │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. Fetch from GitHub (github_client.py)                     │
│    - GET /repos/Textualize/rich                             │
│    - GET /repos/Textualize/rich/readme                      │
│    - Parse JSON response into RepoData dataclass            │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. Domain Extraction (domain_extractor.py)                  │
│    - Match GitHub topics to TOPIC_TO_TECHNICAL              │
│    - Match to TOPIC_TO_VERTICAL                             │
│    - Return list of DomainMatch objects                     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. Semantic Extraction (semantic_extractor.py)              │
│    - Build prompt with README content                       │
│    - POST to Anthropic/OpenAI API                           │
│    - Parse JSON response                                    │
│    - Return SemanticExtraction object                       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. Database Storage (indexer.py)                            │
│    - INSERT INTO repos                                      │
│    - INSERT INTO repo_technical_tags                        │
│    - INSERT INTO repo_vertical_tags                         │
│    - INSERT INTO capabilities                               │
│    - INSERT INTO repo_capabilities                          │
└─────────────────────────────────────────────────────────────┘
```

### Database Schema Relationships

```
repos (1) ←──────────────── (*) repo_technical_tags (*) ──→ (1) technical_domains
  |
  └─── (1) ←────────────── (*) repo_vertical_tags (*) ──→ (1) vertical_domains
  |
  └─── (1) ←────────────── (*) repo_capabilities (*) ──→ (1) capabilities
```

---

## Common Development Tasks

### Task 1: Add a New Technical Domain

**File:** `src/db/init_db.py`

```python
TECHNICAL_DOMAINS = [
    # ... existing domains ...

    # Add your new domain:
    ("security", "Security", None, 0, "Security tools"),
    ("security/scanning", "Vulnerability Scanning", "security", 1, "Security scanners"),
    ("security/auth", "Authentication", "security", 1, "Auth libraries"),
]
```

Then rebuild the database:
```bash
python src/db/init_db.py --reset
```

### Task 2: Add Domain Mappings for Topics

**File:** `src/indexer/domain_extractor.py`

```python
TOPIC_TO_TECHNICAL = {
    # ... existing mappings ...

    # Add your new mappings:
    "security": "security",
    "vulnerability": "security/scanning",
    "authentication": "security/auth",
    "oauth": "security/auth",
}
```

### Task 3: Add a Known Repository Mapping

**File:** `src/indexer/domain_extractor.py`

```python
KNOWN_REPOS = {
    # ... existing repos ...

    # Add explicit mapping for a specific repo:
    "OWASP/dependency-check": [("security/scanning", 1.0)],
}
```

### Task 4: Modify the LLM Prompt

**File:** `src/indexer/semantic_extractor.py`

```python
EXTRACTION_PROMPT = """
Analyze this GitHub repository and extract its capabilities.

Repository: {repo_name}
...

# Modify the prompt here to change what the LLM extracts
"""
```

### Task 5: Add a New CLI Command

**File:** `src/indexer/indexer.py`

```python
def main():
    parser = argparse.ArgumentParser(...)
    subparsers = parser.add_subparsers(...)

    # Add your new command:
    my_parser = subparsers.add_parser("mycommand", help="Description")
    my_parser.add_argument("--option", help="Option description")

    # ... in the if/elif chain:
    elif args.command == "mycommand":
        # Your implementation
        pass
```

---

## Adding New Features

### Feature: Export to JSON

**Goal:** Export indexed repos to a JSON file.

**Step 1:** Add the export method to `RepoIndexer`:

```python
# In src/indexer/indexer.py

def export_json(self, output_path: str) -> None:
    """Export all repos to JSON."""
    import json

    repos = self.db.execute("""
        SELECT full_name, description, stars, language
        FROM repos
        ORDER BY stars DESC
    """).fetchall()

    data = [
        {
            "full_name": r[0],
            "description": r[1],
            "stars": r[2],
            "language": r[3],
        }
        for r in repos
    ]

    with open(output_path, "w") as f:
        json.dump(data, f, indent=2)

    print(f"Exported {len(data)} repos to {output_path}")
```

**Step 2:** Add the CLI command:

```python
# In main():

# Add parser
export_parser = subparsers.add_parser("export", help="Export to JSON")
export_parser.add_argument("output", help="Output file path")

# Add handler
elif args.command == "export":
    indexer.export_json(args.output)
```

**Step 3:** Test it:

```bash
python src/indexer/indexer.py export output.json
```

---

## Testing

### Current State

This project does not yet have automated tests. This is a known technical debt.

### Adding Tests

**Step 1:** Create test directory:
```bash
mkdir tests
touch tests/__init__.py
```

**Step 2:** Create a test file:

```python
# tests/test_domain_extractor.py

import sys
sys.path.insert(0, "src")

from indexer.domain_extractor import DomainExtractor

def test_known_repo_mapping():
    extractor = DomainExtractor()
    tech, vert = extractor.extract(
        full_name="Textualize/rich",
        topics=["python", "terminal"],
        description="Rich text formatting",
    )

    # Check that known repo mapping worked
    assert any(d.slug == "cli-terminal/output-formatting" for d in tech)

def test_topic_mapping():
    extractor = DomainExtractor()
    tech, vert = extractor.extract(
        full_name="unknown/repo",
        topics=["llm", "ai"],
        description="AI tool",
    )

    # Check that topic mapping worked
    assert any(d.slug.startswith("ai-ml") for d in tech)

if __name__ == "__main__":
    test_known_repo_mapping()
    test_topic_mapping()
    print("All tests passed!")
```

**Step 3:** Run tests:
```bash
python tests/test_domain_extractor.py
```

### Priority Test Areas

1. Domain extraction mappings
2. GitHub API error handling
3. Cost control limits
4. Database operations

---

## Debugging

### Print Debugging

```python
# Add print statements
print(f"DEBUG: repo_data = {repo_data}")
print(f"DEBUG: tech_domains = {tech_domains}")
```

### Using Python Debugger (pdb)

```python
# Add breakpoint in code
import pdb; pdb.set_trace()

# Or in Python 3.7+:
breakpoint()
```

Commands in pdb:
- `n` - next line
- `s` - step into function
- `c` - continue
- `p variable` - print variable
- `q` - quit

### VS Code Debugging

1. Open VS Code
2. Go to Run and Debug (Ctrl+Shift+D)
3. Create launch.json:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Index Repo",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/src/indexer/indexer.py",
            "args": ["index", "Textualize/rich", "--skip-semantic"],
            "console": "integratedTerminal"
        }
    ]
}
```

4. Set breakpoints by clicking left of line numbers
5. Press F5 to start debugging

### Common Issues

**"ModuleNotFoundError: No module named 'indexer'"**
- Make sure you're running from the project root
- Check `sys.path` in the script

**"sqlite3.OperationalError: no such table"**
- Run `python src/db/init_db.py` to create tables

**"Rate limited"**
- Add `GITHUB_TOKEN` to `.env`
- Wait for rate limit reset

---

## Contributing

### Before You Start

1. Read [Architecture](ARCHITECTURE.md) to understand the system
2. Check [PROJECT_IDEAS.md](PROJECT_IDEAS.md) for planned features
3. Look at existing code patterns

### Code Style

- Use type hints where practical
- Write docstrings for public functions
- Keep functions focused and small
- Follow existing patterns in the codebase

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test manually
5. Update documentation if needed
6. Submit pull request

### Documentation Requirements

When adding features:
1. Update relevant docs
2. Add examples to USER_GUIDE.md
3. Update CLAUDE.md if it affects AI assistance
4. Add entries to GLOSSARY.md for new terms

---

## Next Steps

- Understand the system: [Architecture](ARCHITECTURE.md)
- See what to build: [PROJECT_IDEAS.md](PROJECT_IDEAS.md)
- Fix issues: [Troubleshooting](TROUBLESHOOTING.md)
- Learn terminology: [Glossary](GLOSSARY.md)
