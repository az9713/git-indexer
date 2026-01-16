# Capability Index Design

> Design document for the shared infrastructure powering Push Model concepts (A, B, C, D)
>
> Created: 2026-01-15

---

## Overview

The Capability Index is a SQLite database that indexes GitHub repositories by **what they can do**, not just keywords. It enables:

- **Concept A** (Adjacent Possible Browser): Navigate capability space visually
- **Concept B** (Infinite Scroll Feed): Generate combination ideas
- **Concept C** (Combination Challenge): Random repo triplets for creativity
- **Concept D** (Start From What You Use): Personalized recommendations

## Design Decisions

| Aspect | Decision | Rationale |
|--------|----------|-----------|
| **Capability Model** | Hybrid: Semantic + Domain + Interface | Rich, multi-dimensional indexing |
| **Extraction Method** | Layered (taxonomy + LLM + code analysis) | Balance cost, quality, consistency |
| **Storage** | SQLite + sqlite-vss | Single file, portable, zero infra |
| **Bootstrap** | Curated lists + domain crawl | ~5-10K high-quality repos for V1 |
| **Taxonomy** | 2D: Technical × Vertical | Enables meaningful intersections |
| **Focus** | Indie dev, AI applications | Not enterprise, not LLM training |

---

## Capability Model

### Three Dimensions

Each repo is indexed across three dimensions:

#### 1. Domain (Layer 1) — What area it operates in

Extracted via: **Predefined taxonomy + dependency analysis**

Two orthogonal taxonomies:
- **Technical**: cli-terminal, web, data, ai-ml, devtools, etc.
- **Vertical**: finance, health, science, education, etc.

#### 2. Semantic (Layer 2) — What it does

Extracted via: **LLM reads README + code structure**

Verb-phrase capabilities like:
- `renders_tables`
- `orchestrates_llm_calls`
- `scrapes_web_pages`

#### 3. Interface (Layer 3) — What it takes and produces

Extracted via: **Code analysis (AST parsing) + LLM fallback**

- Input types (text, JSON, file, etc.)
- Output types (terminal, JSON, file, etc.)
- Primary API classes/functions
- Integration points (what it connects to)

### Example Index Entry

```yaml
repo: rich
url: github.com/Textualize/rich
stars: 45000

domain:
  technical: [cli-terminal/output-formatting]
  vertical: [general]

semantic:
  capabilities:
    - renders_tables
    - displays_progress_bars
    - formats_terminal_output
    - highlights_syntax
  summary: "Terminal formatting library for rich text, tables, and progress bars"

interface:
  type: library
  language: python
  inputs: [python_objects, style_strings]
  outputs: [ansi_terminal_text]
  primary_api: Console
  integrates_with: [jupyter, stdout]
```

---

## Taxonomy

### Technical Domains (Indie-Focused)

```
cli-terminal/
├── argument-parsing       # click, typer, argparse
├── output-formatting      # rich, colorama
└── tui-frameworks         # textual, blessed, bubbletea

web/
├── http-clients           # httpx, requests, aiohttp
├── scraping               # beautifulsoup, scrapy, crawlee
├── frameworks-light       # fastapi, flask, hono, express
├── browser-automation     # playwright, puppeteer, selenium
└── static-sites           # astro, hugo, eleventy

data/
├── transformation         # pandas, polars, jq
├── visualization          # plotly, matplotlib, d3
├── databases-light        # sqlite, duckdb, tinydb
└── pipelines-light        # dagster, prefect (local mode)

ai-ml/  (APPLICATION LAYER ONLY - no training)
├── llm-orchestration      # langchain, llamaindex, dspy
├── agents                 # autogen, crewai, browser-use
├── rag                    # chunking, retrieval, reranking
├── multimodal/
│   ├── vision             # image understanding, OCR
│   ├── audio              # speech-to-text, TTS
│   └── video              # video understanding
├── embeddings             # embedding models, vector ops
├── prompting              # prompt management, templating
├── structured-output      # JSON extraction, function calling
└── local-inference        # ollama, llama.cpp

devtools/
├── testing-light          # pytest, vitest, jest
├── linting                # ruff, eslint, biome
├── git-tools              # gh, git-extras, lazygit
└── scripting              # just, make, task

deployment-simple/         # vercel, fly.io, railway, docker basics
                           # NOT: k8s, terraform, helm

utilities/
├── file-processing        # watchdog, pathlib, glob
├── text-manipulation      # regex, parsers
└── automation             # schedule, cron-like
```

### Vertical Domains

```
finance/
├── trading
├── crypto
└── personal-finance

health/
├── fitness
├── bioinformatics
└── medical-apps

science/
├── physics
├── chemistry
└── research-tools

education/
gaming/                    # game dev tools, not AAA engines
media/
├── audio
├── video
└── image

productivity/
social/
general/                   # no specific vertical
```

---

## Extraction Pipeline

### Layer 1: Domain Extraction

**Method**: Static analysis + taxonomy mapping

```
Input: repo's pyproject.toml / package.json / Cargo.toml
  ↓
Parse dependencies
  ↓
Map known deps to domains (e.g., "langchain" → ai-ml/llm-orchestration)
  ↓
Parse classifiers/keywords if available
  ↓
Output: List of domain slugs with confidence scores
```

**Cost**: ~0 (no LLM)

### Layer 2: Semantic Extraction

**Method**: LLM reads README + directory structure

```
Input: README.md (first 2000 chars) + directory listing + description
  ↓
Prompt: "Extract capabilities as verb phrases..."
  ↓
Output: List of capability slugs + one-line summary
```

**Cost**: ~$0.001-0.01 per repo

### Layer 3: Interface Extraction

**Method**: AST parsing + fallback to LLM

```
Input: Source files (entry points, __init__.py, main.py)
  ↓
Parse public API signatures
  ↓
Extract input/output types from type hints
  ↓
Identify CLI entry points, API routes
  ↓
Output: Interface specification
```

**Cost**: ~0 for code analysis, LLM fallback if needed

---

## Storage Schema

### Tables Overview

| Table | Purpose |
|-------|---------|
| `repos` | Core repo metadata + quality signals |
| `technical_domains` | Technical taxonomy (hierarchical) |
| `vertical_domains` | Vertical taxonomy (hierarchical) |
| `repo_technical_tags` | Repo ↔ technical domain mapping |
| `repo_vertical_tags` | Repo ↔ vertical domain mapping |
| `capabilities` | Semantic capabilities |
| `repo_capabilities` | Repo ↔ capability mapping |
| `repo_interfaces` | Input/output interface specs |
| `repo_embeddings` | Vector embeddings (sqlite-vss) |
| `capability_embeddings` | Capability embeddings (sqlite-vss) |
| `index_sources` | Bootstrap/crawl sources |
| `index_jobs` | Indexing job tracking |

### Key Queries

**Find repos by domain intersection:**
```sql
SELECT r.* FROM repos r
JOIN repo_technical_tags rt ON r.id = rt.repo_id
JOIN repo_vertical_tags rv ON r.id = rv.repo_id
WHERE rt.domain_slug LIKE 'ai-ml%'
  AND rv.domain_slug LIKE 'finance%'
ORDER BY r.stars DESC;
```

**Semantic similarity search:**
```sql
SELECT r.*, distance FROM repo_embeddings e
JOIN repo_embedding_map m ON e.rowid = m.vss_rowid
JOIN repos r ON m.repo_id = r.id
WHERE e.embedding MATCH (SELECT embedding FROM ...)
LIMIT 20;
```

**Domain intersection counts (for Concept A):**
```sql
SELECT technical_domain, vertical_domain, repo_count
FROM v_domain_intersections
ORDER BY repo_count DESC;
```

---

## Bootstrap Strategy

### Phase 1: Seed from Curated Lists (~1000 repos)

Sources:
- `awesome-python`
- `awesome-javascript`
- `awesome-rust`
- `awesome-go`
- GitHub Trending (weekly, monthly)

### Phase 2: Domain Crawl (~5-10K repos)

For each domain in taxonomy:
1. Search GitHub: `topic:{domain} stars:>100`
2. Take top 100-500 by stars
3. Filter by last commit < 1 year
4. Index

### Quality Filters

- Stars > 100 (configurable)
- Last commit within 1 year
- Has README
- Has license
- Not archived

---

## File Structure

```
software_YT_moment_a16z/
├── docs/
│   ├── PROJECT_IDEAS.md
│   └── plans/
│       └── 2026-01-15-capability-index-design.md  (this file)
├── src/
│   ├── db/
│   │   ├── schema.sql
│   │   ├── seed_taxonomy.py
│   │   └── capability_index.db  (generated)
│   ├── indexer/
│   │   ├── github_client.py
│   │   ├── domain_extractor.py
│   │   ├── semantic_extractor.py
│   │   └── interface_extractor.py
│   └── api/
│       └── query.py
└── data/
    └── awesome_lists/           (cached awesome-list repos)
```

---

## Next Steps

1. [x] Design capability model
2. [x] Design taxonomy
3. [x] Design schema
4. [ ] Create SQLite database
5. [ ] Seed taxonomies
6. [ ] Write GitHub crawler
7. [ ] Write extraction pipeline
8. [ ] Bootstrap initial index
9. [ ] Build query API
10. [ ] Connect to Concept A/B/C/D

---

## Open Questions (Deferred)

- Embedding model choice (ada-002 vs local model)
- Rate limiting strategy for GitHub API
- Incremental update strategy (how often to re-index)
- Capability deduplication (merging similar capabilities)
