# CLAUDE.md - AI Assistant Instructions

This file provides context for Claude Code and other AI assistants working on this project.

---

## Project Overview

**Capability Index** is a tool that indexes GitHub repositories by their capabilities (what they can do) rather than just keywords. The goal is to help developers discover tools they didn't know existed.

### Core Concept

Traditional search: "I know I want X" → Search for X
Capability Index: "I don't know what I want" → Browse capability space → Discover X

### Project Status

- **Phase**: MVP Infrastructure Complete
- **What's built**: Database schema, taxonomy, indexing pipeline
- **What's next**: Build user-facing applications (Concepts A, B, C, D in PROJECT_IDEAS.md)

---

## Key Files and Their Purposes

### Source Code

| File | Purpose | When to Modify |
|------|---------|----------------|
| `src/db/schema.sql` | Database structure | Adding new tables/columns |
| `src/db/init_db.py` | DB initialization + taxonomy seeding | Adding new domains |
| `src/indexer/github_client.py` | GitHub API wrapper | Fetching more repo data |
| `src/indexer/domain_extractor.py` | Maps repos to domains | Adding domain mappings |
| `src/indexer/semantic_extractor.py` | LLM capability extraction | Changing prompts/models |
| `src/indexer/indexer.py` | Main CLI orchestrator | Adding commands/features |

### Documentation

| File | Purpose |
|------|---------|
| `docs/PROJECT_IDEAS.md` | Product concepts and evolution |
| `docs/plans/2026-01-15-capability-index-design.md` | Technical design document |
| `docs/QUICK_START.md` | User tutorials |
| `docs/USER_GUIDE.md` | Complete user documentation |
| `docs/DEVELOPER_GUIDE.md` | Developer setup and contribution |
| `docs/ARCHITECTURE.md` | System design explanation |

### Configuration

| File | Purpose |
|------|---------|
| `.env.example` | Template for API keys |
| `.env` | Actual API keys (user creates this) |

---

## Common Tasks

### Running the Indexer

```bash
# Index a single repo (no LLM, free)
python src/indexer/indexer.py index owner/repo --skip-semantic

# Index with LLM extraction (requires API key)
python src/indexer/indexer.py index owner/repo

# Batch index with cost control
python src/indexer/indexer.py batch data/sample_repos.txt --budget 1.0

# Search indexed repos
python src/indexer/indexer.py search "query"

# View statistics
python src/indexer/indexer.py stats
```

### Resetting the Database

```bash
python src/db/init_db.py --reset
```

### Adding a New Domain to Taxonomy

1. Edit `src/db/init_db.py`
2. Add entry to `TECHNICAL_DOMAINS` or `VERTICAL_DOMAINS` list
3. Run `python src/db/init_db.py --reset` to rebuild

### Adding Domain Mappings

1. Edit `src/indexer/domain_extractor.py`
2. Add entries to `TOPIC_TO_TECHNICAL`, `TOPIC_TO_VERTICAL`, or `KNOWN_REPOS`

---

## Architecture Summary

### Three-Layer Extraction

```
GitHub Repo
    ↓
┌─────────────────────────────────────────────────────┐
│ Layer 1: Domain Extraction (FREE)                   │
│ - Matches GitHub topics to taxonomy                 │
│ - Analyzes dependencies                             │
│ Output: technical domains, vertical domains         │
└─────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────┐
│ Layer 2: Semantic Extraction (LLM - ~$0.005/repo)   │
│ - Sends README to Claude/GPT                        │
│ - Extracts capability verb phrases                  │
│ Output: capabilities, summary                       │
└─────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────┐
│ Layer 3: Interface Extraction (planned)             │
│ - Parses code signatures                            │
│ Output: inputs, outputs, integrations               │
└─────────────────────────────────────────────────────┘
    ↓
SQLite Database (capability_index.db)
```

### Database Schema (Key Tables)

- `repos` - Repository metadata
- `technical_domains` - Technical taxonomy (cli, web, data, ai-ml...)
- `vertical_domains` - Vertical taxonomy (finance, health, science...)
- `repo_technical_tags` - Links repos to technical domains
- `repo_vertical_tags` - Links repos to vertical domains
- `capabilities` - Semantic capability phrases
- `repo_capabilities` - Links repos to capabilities

---

## Design Decisions

### Why SQLite?

- Zero infrastructure needed
- Single portable file
- Sufficient for MVP (can migrate to Postgres later)
- sqlite-vss extension available for vector search

### Why Two Taxonomies?

- **Technical** (how it works): Enables "show me all CLI tools"
- **Vertical** (what domain it serves): Enables "show me finance tools"
- Intersection enables: "show me CLI tools for finance"

### Why LLM for Semantic Extraction?

- READMEs are unstructured prose
- Capabilities are semantic, not syntactic
- Rule-based extraction would miss nuance
- Cost is manageable with controls

---

## Future Development (Product Concepts)

The capability index is infrastructure for these planned applications:

### Concept A: "Adjacent Possible" Browser
Visual map where users browse capability space and discover intersections.

### Concept B: "Infinite Scroll of Ideas"
TikTok-style feed of generated repo combination ideas.

### Concept C: "Combination Challenge" Game
Gamified creativity: given 3 random repos, imagine what you'd build.

### Concept D: "Start From What You Use"
Personalized recommendations based on user's GitHub profile.

See `docs/PROJECT_IDEAS.md` for full details.

---

## Code Style and Conventions

### Python

- Python 3.10+ required (uses `|` union types)
- No external dependencies for core functionality (stdlib only)
- Type hints encouraged but not required
- Docstrings for public functions

### SQL

- `IF NOT EXISTS` for all CREATE statements
- Foreign keys enabled via PRAGMA
- Indexes on frequently queried columns

### Documentation

- Markdown for all docs
- Step-by-step instructions for anything non-trivial
- Examples for every feature

---

## Testing

Currently no automated tests. When adding:

```bash
# Run tests (future)
python -m pytest tests/
```

Priority test areas:
1. Domain extraction mappings
2. GitHub API error handling
3. Cost control limits

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GITHUB_TOKEN` | No (but recommended) | Higher GitHub API rate limits |
| `ANTHROPIC_API_KEY` | For LLM | Claude API key |
| `OPENAI_API_KEY` | For LLM | OpenAI API key |
| `LLM_PROVIDER` | No | Default: "anthropic". Options: "anthropic", "openai" |

---

## Common Issues

### "Rate limited" from GitHub
- Add `GITHUB_TOKEN` to `.env`
- Wait for rate limit reset (shown in error)

### "ANTHROPIC_API_KEY not set"
- Create `.env` file from `.env.example`
- Add your API key
- Or use `--skip-semantic` to skip LLM extraction

### Unicode errors on Windows
- Fixed in indexer.py (replaced unicode star with "stars")
- If you see similar issues, avoid unicode in print statements

---

## Contributing

1. Read `docs/DEVELOPER_GUIDE.md` for setup
2. Read `docs/ARCHITECTURE.md` for system understanding
3. Check `docs/PROJECT_IDEAS.md` for what to build next
4. Follow existing code patterns
5. Add documentation for new features

---

## Questions to Ask Users

When users request features, clarify:

1. **Which concept?** (A, B, C, D, or new)
2. **Web or CLI?** (affects architecture significantly)
3. **Cost tolerance?** (LLM usage budget)
4. **Scale?** (10 repos vs 10,000 repos)
