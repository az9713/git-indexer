# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**git-indexer** indexes GitHub repositories by their capabilities (what they can do) rather than just keywords. The goal is to help developers discover tools they didn't know existed.

**Status**: MVP Infrastructure Complete - database schema, taxonomy, and indexing pipeline are built. Next phase is building user-facing applications (see `docs/PROJECT_IDEAS.md` for Concepts A-D).

## Commands

```bash
# Initialize/reset database
python src/db/init_db.py
python src/db/init_db.py --reset  # Reset and rebuild

# Index a single repo (free, no LLM)
python src/indexer/indexer.py index owner/repo --skip-semantic

# Index with LLM extraction (requires API key)
python src/indexer/indexer.py index owner/repo

# Batch index with cost control
python src/indexer/indexer.py batch data/sample_repos.txt --budget 1.0
python src/indexer/indexer.py batch data/sample_repos.txt --dry-run  # Cost estimate only

# Search and stats
python src/indexer/indexer.py search "query"
python src/indexer/indexer.py stats
```

## Architecture

### Three-Layer Extraction Pipeline

```
GitHub Repo → Layer 1 (Domain) → Layer 2 (Semantic) → Layer 3 (Interface) → SQLite
```

| Layer | What | Method | Cost | File |
|-------|------|--------|------|------|
| Domain | Technical + vertical categories | Rules + dependency analysis | Free | `domain_extractor.py` |
| Semantic | Capability verb phrases | LLM (Claude/GPT) | ~$0.005/repo | `semantic_extractor.py` |
| Interface | Inputs, outputs, integrations | Code analysis | Free | (planned) |

### Key Data Flow

1. `indexer.py` orchestrates the pipeline via `RepoIndexer` class
2. `github_client.py` fetches repo metadata, README, and file tree
3. `domain_extractor.py` maps GitHub topics to taxonomy using `TOPIC_TO_TECHNICAL`/`TOPIC_TO_VERTICAL` dicts and `KNOWN_REPOS` overrides
4. `semantic_extractor.py` sends README to LLM, extracts capability verb phrases
5. Results stored in SQLite (`capability_index.db`)

### Database Schema (Key Tables)

- `repos` - Repository metadata with `extraction_status` (pending/partial/complete)
- `technical_domains` / `vertical_domains` - Taxonomy lookup tables
- `repo_technical_tags` / `repo_vertical_tags` - Many-to-many repo↔domain links
- `capabilities` - Semantic capability phrases extracted by LLM
- `repo_capabilities` - Many-to-many repo↔capability links

### Dual Taxonomy Design

- **Technical** (how it works): cli, web, data, ai-ml, etc.
- **Vertical** (what domain it serves): finance, health, science, etc.
- Enables queries like "show me CLI tools for finance"

## Environment Variables

| Variable | Purpose |
|----------|---------|
| `GITHUB_TOKEN` | Higher GitHub API rate limits (recommended) |
| `ANTHROPIC_API_KEY` | Claude API for semantic extraction |
| `OPENAI_API_KEY` | OpenAI API alternative |
| `LLM_PROVIDER` | "anthropic" (default) or "openai" |

Copy `.env.example` to `.env` and add keys.

## Extending the System

### Add a new domain to taxonomy
1. Edit `TECHNICAL_DOMAINS` or `VERTICAL_DOMAINS` in `src/db/init_db.py`
2. Run `python src/db/init_db.py --reset`

### Add domain mappings for GitHub topics
Edit `src/indexer/domain_extractor.py`:
- `TOPIC_TO_TECHNICAL` - Maps topics like "cli" → technical domain slugs
- `TOPIC_TO_VERTICAL` - Maps topics like "finance" → vertical domain slugs
- `KNOWN_REPOS` - Override mappings for specific repos

## Code Conventions

- Python 3.10+ (uses `|` union types)
- stdlib only for core functionality (no external dependencies)
- All database CREATE statements use `IF NOT EXISTS`
- Foreign keys enabled via PRAGMA

## Windows Note

Avoid unicode characters in print statements - use ASCII alternatives (e.g., "stars" not "★").
