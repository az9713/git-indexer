# Glossary

> Technical terms explained in plain language.

---

## A

### API (Application Programming Interface)
A way for programs to talk to each other. When we "call the GitHub API," we're asking GitHub's servers to send us data in a format our program can understand.

**Example:** Instead of visiting github.com in a browser, our code asks the API: "Give me information about the repository Textualize/rich" and gets back structured data.

### API Key
A secret password that identifies your application to a service. Like a library card that proves you're allowed to borrow books.

**Example:** `sk-ant-xxxxxxxxxxxx` is an Anthropic API key that lets you use Claude.

### Anthropic
The company that makes Claude, an AI assistant. One of the LLM providers we support.

---

## B

### Batch Processing
Processing multiple items at once instead of one at a time.

**Example:** Instead of indexing one repo, then another, then another, batch processing lets you index 100 repos from a list file.

---

## C

### Capability
What a piece of software can *do*. Expressed as a verb phrase.

**Example:** The `rich` library has capabilities like "renders_tables" and "formats_terminal_output."

### CLI (Command-Line Interface)
A text-based way to interact with a program. You type commands, the program responds with text.

**Example:** `python src/indexer/indexer.py index owner/repo` is a CLI command.

### Confidence Score
A number from 0.0 to 1.0 indicating how sure we are about a classification.

- 1.0 = Very confident (explicit mapping)
- 0.9 = Confident (topic match)
- 0.6 = Somewhat confident (keyword match)
- 0.5 = Default guess

---

## D

### Database
A structured way to store and retrieve data. We use SQLite, which stores everything in a single file.

### Dataclass
A Python feature that makes it easy to create classes that mainly hold data.

```python
@dataclass
class RepoData:
    name: str
    stars: int
```

### Dependency
A piece of software that another piece of software needs to work.

**Example:** If your code uses the `requests` library, then `requests` is a dependency.

### Domain
A category or area of software. We have two types:
- **Technical domain**: *How* the software works (CLI, web, data, AI)
- **Vertical domain**: *What industry* it serves (finance, health, science)

### Dry Run
Testing what would happen without actually doing it.

**Example:** `--dry-run` shows how much indexing would cost without spending any money.

---

## E

### Embedding
A way to represent text as numbers (a list of decimal values). Embeddings let computers compare how "similar" two pieces of text are.

**Example:** "terminal formatting" and "CLI output styling" would have similar embeddings because they mean similar things.

### Environment Variable
A value set outside your code that your code can read. Used for configuration, especially secrets like API keys.

**Example:** `GITHUB_TOKEN` is an environment variable containing your GitHub access token.

### Extraction
The process of pulling out useful information from raw data.

**Example:** "Semantic extraction" pulls capability phrases from a README file.

---

## F

### Foreign Key
In a database, a field in one table that refers to a row in another table.

**Example:** `repo_id` in the `repo_technical_tags` table points to a row in the `repos` table.

---

## G

### Git
A system for tracking changes to code over time. Created by Linus Torvalds (who also created Linux).

### GitHub
A website that hosts Git repositories. The world's largest collection of open-source code.

### GitHub API
The programmatic interface to GitHub. Lets you fetch repository information, search for repos, etc.

### GPT
Generative Pre-trained Transformer. A type of AI model. OpenAI's GPT-4 is one example.

---

## H

### Hierarchical
Organized in levels, like a tree. Our taxonomy is hierarchical:
```
ai-ml (parent)
├── agents (child)
├── llm-orchestration (child)
└── rag (child)
```

---

## I

### Index (noun)
A database or data structure optimized for searching.

**Example:** The Capability Index is a database that lets you search for repos by what they do.

### Index (verb)
To add something to an index.

**Example:** "Index this repository" means add it to our database.

---

## J

### JSON (JavaScript Object Notation)
A text format for structured data. Looks like:
```json
{
  "name": "rich",
  "stars": 55000,
  "topics": ["python", "cli"]
}
```

### Junction Table
A database table that connects two other tables in a many-to-many relationship.

**Example:** `repo_technical_tags` connects `repos` to `technical_domains`.

---

## L

### Layer (in extraction)
A stage in our multi-step process of understanding a repository:
- Layer 1: Domain extraction (free, rule-based)
- Layer 2: Semantic extraction (LLM, paid)
- Layer 3: Interface extraction (planned)

### LLM (Large Language Model)
An AI that can understand and generate text. Claude and GPT are LLMs.

---

## M

### Mapping
A connection between one thing and another.

**Example:** We "map" the GitHub topic "cli" to the domain "cli-terminal".

### Many-to-Many
A database relationship where multiple items on one side can connect to multiple items on the other.

**Example:** One repo can have many domains, and one domain can have many repos.

### MVP (Minimum Viable Product)
The simplest version of a product that still provides value. Build this first, then improve.

---

## O

### OpenAI
The company that makes GPT (ChatGPT). One of the LLM providers we support.

---

## P

### Parser
Code that reads structured text and turns it into data a program can use.

**Example:** A JSON parser reads `{"name": "rich"}` and gives you an object with a `name` property.

### PATH
A system setting that tells your computer where to find programs.

**Example:** If Python isn't in your PATH, typing `python` gives an error.

### Primary Key
The unique identifier for a row in a database table.

**Example:** `id` is typically the primary key.

### Provider
A company that provides a service.

**Example:** Anthropic and OpenAI are "LLM providers."

### Pull Model
An approach where the user initiates (pulls) information by asking questions.

**Example:** Google search is pull - you type a query to get results.

### Push Model
An approach where the system proactively sends (pushes) information to the user.

**Example:** TikTok is push - content comes to you without searching.

---

## R

### Rate Limit
A restriction on how many requests you can make in a time period.

**Example:** GitHub allows 60 API requests per hour without authentication.

### README
A file (usually README.md) that explains what a project is and how to use it.

### Repository (Repo)
A collection of code, usually stored on GitHub.

**Example:** `Textualize/rich` is a repository.

### Rule-Based
Using explicit rules (if X then Y) rather than machine learning.

**Example:** "If topic contains 'cli', map to cli-terminal domain" is a rule.

---

## S

### Schema
The structure of a database - what tables exist and what columns they have.

### Semantic
Related to meaning, not just syntax.

**Example:** "Semantic search" finds things by meaning, not just keyword matching.

### Slug
A URL-friendly identifier, usually lowercase with hyphens.

**Example:** `cli-terminal/output-formatting` is a domain slug.

### SQLite
A database engine that stores everything in a single file. No server required.

### Stdlib (Standard Library)
The built-in modules that come with a programming language.

**Example:** Python's stdlib includes `sqlite3`, `json`, `urllib` - no installation needed.

---

## T

### Taxonomy
A classification system organized into categories and subcategories.

**Example:** Our taxonomy classifies repos into technical domains (cli, web, data) and vertical domains (finance, health).

### Terminal
A text-based interface to your computer. Also called command prompt, shell, or console.

### Token (API)
A string that authenticates you to an API.

**Example:** `ghp_xxxxxxxxxxxx` is a GitHub token.

### Token (LLM)
A piece of text that an LLM processes. Roughly 4 characters or 0.75 words.

**Cost is often measured in tokens:** "This API costs $0.01 per 1000 tokens."

### TUI (Terminal User Interface)
A graphical interface that runs in a terminal, using text characters.

**Example:** The `textual` library lets you build TUIs in Python.

---

## U

### URL (Uniform Resource Locator)
A web address.

**Example:** `https://github.com/Textualize/rich`

### urllib
Python's built-in library for making web requests.

---

## V

### Vector
A list of numbers. Used in embeddings to represent text mathematically.

**Example:** `[0.1, -0.5, 0.3, ...]` is a vector.

### Vector Search
Searching by similarity of vectors rather than exact keyword matching.

**Example:** Find repos "similar to" this one, even if they use different words.

### Vertical (Domain)
An industry or use-case category.

**Example:** "Finance" and "health" are vertical domains.

### Virtual Environment (venv)
An isolated Python environment with its own packages. Prevents conflicts between projects.

```bash
python -m venv venv     # Create
source venv/bin/activate  # Activate (Mac/Linux)
venv\Scripts\activate     # Activate (Windows)
```

---

## W

### Wrapper
Code that simplifies using another piece of code.

**Example:** `GitHubClient` is a wrapper around the raw GitHub API.

---

## Quick Reference: Acronyms

| Acronym | Meaning |
|---------|---------|
| API | Application Programming Interface |
| CLI | Command-Line Interface |
| DB | Database |
| FK | Foreign Key |
| GPT | Generative Pre-trained Transformer |
| JSON | JavaScript Object Notation |
| LLM | Large Language Model |
| MVP | Minimum Viable Product |
| PK | Primary Key |
| RAG | Retrieval-Augmented Generation |
| SQL | Structured Query Language |
| TUI | Terminal User Interface |
| URL | Uniform Resource Locator |

---

## Common Command Patterns

```bash
# Pattern: python path/to/script.py command arguments --options
python src/indexer/indexer.py index owner/repo --skip-semantic

# Breaking it down:
# python                    - Run Python interpreter
# src/indexer/indexer.py    - The script to run
# index                     - The command (what to do)
# owner/repo                - The argument (what to do it to)
# --skip-semantic           - An option (how to do it)
```

---

## File Extensions

| Extension | Meaning |
|-----------|---------|
| `.py` | Python source code |
| `.sql` | SQL (database) commands |
| `.db` | SQLite database file |
| `.md` | Markdown (formatted text) |
| `.txt` | Plain text |
| `.json` | JSON data |
| `.env` | Environment variables |
