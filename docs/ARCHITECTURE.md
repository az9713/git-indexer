# Architecture Guide

> Understanding how Capability Index works under the hood.

---

## Table of Contents

1. [Big Picture](#big-picture)
2. [Design Philosophy](#design-philosophy)
3. [System Components](#system-components)
4. [Data Flow](#data-flow)
5. [Database Design](#database-design)
6. [The Three-Layer Extraction Model](#the-three-layer-extraction-model)
7. [Cost Model](#cost-model)
8. [Future Architecture](#future-architecture)

---

## Big Picture

### What Problem Are We Solving?

**The Discovery Problem:**
- GitHub has millions of repositories
- Search requires knowing what to search for
- Developers are trapped in their own knowledge silos
- Valuable tools go undiscovered

**Our Solution:**
- Index repositories by **what they can do** (capabilities)
- Organize into **browsable taxonomies** (domains)
- Enable **serendipitous discovery** (push, not pull)

### System Overview Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                              │
│                    (CLI today, Web/GUI planned)                     │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         INDEXER LAYER                               │
│  ┌──────────────┐  ┌──────────────────┐  ┌────────────────────┐    │
│  │   GitHub     │  │     Domain       │  │     Semantic       │    │
│  │   Client     │  │    Extractor     │  │     Extractor      │    │
│  │  (fetches)   │  │  (rules-based)   │  │   (LLM-powered)    │    │
│  └──────────────┘  └──────────────────┘  └────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         DATA LAYER                                  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    SQLite Database                            │  │
│  │  repos │ technical_domains │ capabilities │ repo_*_tags      │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      EXTERNAL SERVICES                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │   GitHub     │  │  Anthropic   │  │   OpenAI     │              │
│  │     API      │  │   (Claude)   │  │    (GPT)     │              │
│  └──────────────┘  └──────────────┘  └──────────────┘              │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Design Philosophy

### 1. Progressive Enhancement

The system works at different levels of investment:

| Level | What You Get | Cost |
|-------|--------------|------|
| **Basic** | Domain tags only | Free |
| **Full** | Domains + Capabilities | ~$0.005/repo |
| **Future** | + Interface analysis | Free |

You can start free and add LLM extraction later.

### 2. Local-First

- **SQLite** database (single file, no server)
- **No dependencies** beyond Python stdlib for core
- **Portable** - copy the .db file anywhere
- **Private** - your data stays on your machine

### 3. Cost Transparency

- Every LLM call has a cost
- Dry-run shows estimates before spending
- Multiple controls (budget, limits, thresholds)
- Clear cost tracking in output

### 4. Separation of Concerns

```
GitHub API knowledge     → github_client.py
Domain mapping rules     → domain_extractor.py
LLM interaction          → semantic_extractor.py
Orchestration + CLI      → indexer.py
Data storage             → schema.sql, init_db.py
```

Each component has one job and does it well.

---

## System Components

### 1. GitHub Client (`github_client.py`)

**Responsibility:** Fetch data from GitHub API

**Key Classes:**
```python
@dataclass
class RepoData:
    github_id: int
    full_name: str      # "owner/name"
    description: str
    stars: int
    language: str
    topics: list[str]   # GitHub topic tags
    ...

class GitHubClient:
    def get_repo(owner, name) -> RepoData
    def get_readme(owner, name) -> str | None
    def get_file_tree(owner, name, branch) -> list[str]
    def search_repos(query, sort, order) -> list[dict]
```

**Design Decisions:**
- Uses `urllib` (stdlib) instead of `requests` (no deps)
- Handles rate limiting automatically
- Supports optional `GITHUB_TOKEN` for higher limits

### 2. Domain Extractor (`domain_extractor.py`)

**Responsibility:** Map repos to taxonomy domains using rules

**Key Data Structures:**
```python
# Mapping tables
TOPIC_TO_TECHNICAL = {
    "cli": "cli-terminal",
    "llm": "ai-ml/llm-orchestration",
    ...
}

TOPIC_TO_VERTICAL = {
    "finance": "finance",
    "trading": "finance/trading",
    ...
}

KNOWN_REPOS = {
    "Textualize/rich": [("cli-terminal/output-formatting", 1.0)],
    ...
}
```

**Algorithm:**
1. Check if repo is in `KNOWN_REPOS` (highest confidence)
2. Match GitHub topics against `TOPIC_TO_*` maps
3. Scan description for keywords
4. Default to "general" vertical if none match
5. Deduplicate, keeping highest confidence

**Why Rule-Based?**
- Free (no API cost)
- Deterministic (same input = same output)
- Fast (no network calls)
- Editable (add mappings easily)

### 3. Semantic Extractor (`semantic_extractor.py`)

**Responsibility:** Use LLM to extract capabilities

**Key Classes:**
```python
@dataclass
class SemanticExtraction:
    capabilities: list[str]  # ["renders_tables", "formats_output"]
    summary: str             # One-line description

class SemanticExtractor:
    def __init__(provider: str)  # "anthropic" or "openai"
    def extract(repo_name, description, readme, file_tree) -> SemanticExtraction
```

**The Prompt:**
```
Analyze this GitHub repository and extract its capabilities.

Repository: {repo_name}
Description: {description}
README (excerpt): {readme}
Directory structure: {file_tree}

Extract:
1. capabilities: A list of 3-8 verb phrases (e.g., "renders_tables")
2. summary: A single sentence (max 15 words)

Respond in JSON format:
{"capabilities": [...], "summary": "..."}
```

**Design Decisions:**
- Supports multiple providers (Anthropic, OpenAI)
- Uses cheaper models (claude-sonnet, gpt-4o-mini)
- Truncates README to control token usage
- Parses JSON from LLM response

### 4. Main Indexer (`indexer.py`)

**Responsibility:** Orchestrate the pipeline, provide CLI

**Key Classes:**
```python
class RepoIndexer:
    def __init__(llm_provider, budget, max_llm_calls, min_stars)
    def index_repo(owner, name, skip_semantic) -> int
    def index_batch(repo_list, skip_semantic)
    def search(query, limit) -> list[dict]
    def stats() -> dict
```

**Cost Control Flow:**
```
Check budget remaining
    ↓ (under budget?)
Check max_llm_calls
    ↓ (under limit?)
Check min_stars
    ↓ (repo meets threshold?)
Run LLM extraction
    ↓
Increment counters
```

---

## Data Flow

### Indexing a Single Repository

```
Input: "Textualize/rich"
           │
           ▼
    ┌──────────────┐
    │ GitHub API   │ → GET /repos/Textualize/rich
    │              │ → GET /repos/Textualize/rich/readme
    └──────────────┘
           │
           ▼
    RepoData {
        full_name: "Textualize/rich"
        stars: 55000
        topics: ["python", "terminal", "cli"]
        description: "Rich text..."
    }
           │
           ▼
    ┌──────────────────┐
    │ Domain Extractor │
    └──────────────────┘
           │
           ▼
    Technical: ["cli-terminal/output-formatting"]
    Vertical: ["general"]
           │
           ▼
    ┌────────────────────┐
    │ Semantic Extractor │ → POST to Anthropic/OpenAI
    └────────────────────┘
           │
           ▼
    Capabilities: ["renders_tables", "formats_output", ...]
    Summary: "Terminal formatting library..."
           │
           ▼
    ┌──────────────┐
    │   SQLite     │ → INSERT INTO repos, capabilities, etc.
    └──────────────┘
```

### Search Query Flow

```
Input: search "terminal"
           │
           ▼
    ┌──────────────┐
    │   SQLite     │
    └──────────────┘
           │
    SELECT repos.*, GROUP_CONCAT(domains)
    FROM repos
    JOIN repo_technical_tags ...
    WHERE full_name LIKE '%terminal%'
       OR description LIKE '%terminal%'
       OR summary LIKE '%terminal%'
    ORDER BY stars DESC
           │
           ▼
    Results [
        {full_name: "Textualize/rich", stars: 55000, ...},
        {full_name: "Textualize/textual", stars: 23000, ...},
    ]
```

---

## Database Design

### Entity-Relationship Diagram

```
┌─────────────────┐
│     repos       │
├─────────────────┤
│ id (PK)         │
│ github_id       │
│ full_name       │◄───────────────────────┐
│ owner           │                        │
│ name            │                        │
│ description     │                        │
│ stars           │                        │
│ language        │                        │
│ extraction_status                        │
│ summary         │                        │
└─────────────────┘                        │
         │                                 │
         │ 1:N                             │
         ▼                                 │
┌─────────────────────┐    ┌──────────────────────────┐
│ repo_technical_tags │    │  repo_vertical_tags      │
├─────────────────────┤    ├──────────────────────────┤
│ repo_id (FK)        │    │  repo_id (FK)            │
│ domain_slug (FK)    │    │  domain_slug (FK)        │
│ confidence          │    │  confidence              │
│ source              │    │  source                  │
└─────────────────────┘    └──────────────────────────┘
         │                            │
         │ N:1                        │ N:1
         ▼                            ▼
┌─────────────────────┐    ┌──────────────────────────┐
│ technical_domains   │    │  vertical_domains        │
├─────────────────────┤    ├──────────────────────────┤
│ id (PK)             │    │  id (PK)                 │
│ slug (UNIQUE)       │    │  slug (UNIQUE)           │
│ name                │    │  name                    │
│ parent_slug (FK)    │    │  parent_slug (FK)        │
│ depth               │    │  depth                   │
│ description         │    │  description             │
└─────────────────────┘    └──────────────────────────┘

┌─────────────────┐         ┌─────────────────────┐
│  capabilities   │◄────────│  repo_capabilities  │
├─────────────────┤         ├─────────────────────┤
│ id (PK)         │         │ repo_id (FK)        │
│ slug (UNIQUE)   │         │ capability_id (FK)  │
│ name            │         │ confidence          │
│ description     │         └─────────────────────┘
└─────────────────┘
```

### Key Design Decisions

**1. Hierarchical Taxonomy with `parent_slug`**

```sql
-- Allows querying all children of a domain
SELECT * FROM technical_domains
WHERE slug LIKE 'ai-ml%';  -- Gets ai-ml and all sub-domains
```

**2. Many-to-Many with Junction Tables**

A repo can have multiple domains, and a domain can have multiple repos.

```sql
-- Find all repos in ai-ml domain
SELECT r.* FROM repos r
JOIN repo_technical_tags rt ON r.id = rt.repo_id
WHERE rt.domain_slug LIKE 'ai-ml%';
```

**3. Confidence Scores**

Each tag has a confidence (0.0 to 1.0):
- 1.0 = Known repo mapping (explicit)
- 0.9 = Topic match
- 0.6 = Keyword in description
- 0.5 = Default

**4. Extraction Status**

```sql
extraction_status TEXT  -- 'pending', 'partial', 'complete', 'failed'
```
- `partial` = Domain extraction done, semantic skipped
- `complete` = All extraction done

---

## The Three-Layer Extraction Model

### Layer 1: Domain Extraction (Free)

**What:** Maps repo to predefined taxonomy categories

**How:** Rule-based matching:
1. Known repo → explicit mapping
2. GitHub topics → domain mapping
3. Keywords in description → domain mapping

**Output:** Technical domains + Vertical domains

**Cost:** $0 (no API calls)

### Layer 2: Semantic Extraction (LLM)

**What:** Extracts capability verb phrases

**How:** Send README to LLM, parse JSON response

**Output:** Capabilities list + Summary

**Cost:** ~$0.005/repo (varies by provider/model)

### Layer 3: Interface Extraction (Planned)

**What:** Extract input/output types, API signatures

**How:** Parse code (AST analysis) + LLM fallback

**Output:** Inputs, outputs, integrations

**Cost:** Mostly free (code analysis), LLM fallback if needed

### Why Three Layers?

| Concern | Solution |
|---------|----------|
| Cost | Expensive extraction is optional |
| Speed | Rule-based extraction is instant |
| Quality | LLM provides semantic understanding |
| Scalability | Can index millions with Layer 1 only |
| Flexibility | Add LLM to high-value repos later |

---

## Cost Model

### Per-Repo Costs

| Operation | Cost |
|-----------|------|
| GitHub API call | Free (with limits) |
| Domain extraction | Free |
| Semantic extraction (Anthropic) | ~$0.005 |
| Semantic extraction (OpenAI) | ~$0.002 |

### Scaling Estimates

| Repos | Domain Only | + Anthropic | + OpenAI |
|-------|-------------|-------------|----------|
| 100 | $0 | $0.50 | $0.20 |
| 1,000 | $0 | $5.00 | $2.00 |
| 10,000 | $0 | $50.00 | $20.00 |
| 100,000 | $0 | $500.00 | $200.00 |

### Cost Control Mechanisms

```python
# Budget limit (stops after spending $X)
--budget 10.0

# Call limit (stops after N LLM calls)
--max-llm 100

# Star threshold (only LLM for popular repos)
--min-stars 1000

# Skip entirely
--skip-semantic
```

---

## Future Architecture

### Planned: Vector Search

```
┌─────────────────────────────────────────┐
│         Current: Keyword Search         │
│                                         │
│  SELECT * FROM repos                    │
│  WHERE description LIKE '%terminal%'    │
└─────────────────────────────────────────┘

                    ▼

┌─────────────────────────────────────────┐
│         Future: Vector Search           │
│                                         │
│  1. Generate embedding for repo         │
│  2. Store in vector table (sqlite-vss)  │
│  3. Query: "find similar to X"          │
│     → Vector similarity search          │
└─────────────────────────────────────────┘
```

**sqlite-vss** enables semantic similarity search without changing databases.

### Planned: Web Interface

```
CLI (current)
     │
     ▼
┌─────────────────────────────────────────┐
│              API Layer                  │
│         (FastAPI or Flask)              │
└─────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────┐
│            Web Frontend                 │
│   (Concept A: Capability Browser)       │
│   (Concept B: Infinite Scroll Feed)     │
│   (Concept C: Combination Game)         │
│   (Concept D: Personal Recommendations) │
└─────────────────────────────────────────┘
```

### Planned: Incremental Updates

```
Current: Full re-index
Future:
  1. Track last_indexed timestamp
  2. Check GitHub for changes
  3. Re-extract only if changed
  4. Scheduled background updates
```

---

## Key Takeaways

1. **Local-first, portable** - SQLite, no server, copy anywhere
2. **Progressive enhancement** - Start free, add LLM later
3. **Transparent costs** - Know before you spend
4. **Extensible taxonomy** - Add domains easily
5. **Separation of concerns** - Each component has one job
6. **Future-ready** - Designed for vector search and web UI

---

## Related Documents

- [Developer Guide](DEVELOPER_GUIDE.md) - How to modify the code
- [Project Ideas](PROJECT_IDEAS.md) - Product concepts
- [Design Document](plans/2026-01-15-capability-index-design.md) - Original design
