# User Guide

> Complete reference for using Capability Index.

---

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Basic Concepts](#basic-concepts)
4. [Command Reference](#command-reference)
5. [Configuration](#configuration)
6. [Cost Management](#cost-management)
7. [Best Practices](#best-practices)
8. [Advanced Usage](#advanced-usage)

---

## Introduction

### What is Capability Index?

Capability Index is a command-line tool that helps you discover GitHub repositories by analyzing **what they can do** rather than just their names.

### Why Use It?

**Traditional GitHub search:**
- You must know what to search for
- Results are keyword-based
- Easy to miss tools you don't know exist

**Capability Index:**
- Browse by capability ("shows tables", "scrapes websites")
- Browse by domain (AI tools, finance tools)
- Discover tools you didn't know to search for

### Who Is This For?

- **Developers** looking for tools to use
- **Indie hackers** exploring what to build next
- **Learners** discovering the software ecosystem
- **Researchers** mapping the landscape of tools

---

## Installation

### System Requirements

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| Python | 3.10 | 3.11 or 3.12 |
| Disk Space | 100 MB | 1 GB |
| RAM | 512 MB | 2 GB |
| Internet | Required | Required |

### Step-by-Step Installation

#### Step 1: Verify Python Installation

Open a terminal and run:

```bash
python --version
```

**Expected output:** `Python 3.10.x` or higher

**If Python is not installed:**
1. Go to https://www.python.org/downloads/
2. Download the latest Python 3.x
3. Run the installer
4. **Important:** Check "Add Python to PATH" during installation
5. Restart your terminal
6. Verify with `python --version`

#### Step 2: Get the Project Files

**Option A: Clone with Git**
```bash
git clone https://github.com/your-username/capability-index.git
cd capability-index
```

**Option B: Download ZIP**
1. Download the ZIP file
2. Extract to a folder
3. Open terminal in that folder

#### Step 3: Initialize the Database

```bash
python src/db/init_db.py
```

**Expected output:**
```
Database initialized:
  - Technical domains: 37
  - Vertical domains: 21
```

#### Step 4: Verify Installation

```bash
python src/indexer/indexer.py stats
```

**Expected output:**
```
Database Statistics:
  repos: 0
  capabilities: 0
  technical_domains: 37
  vertical_domains: 21
```

**Installation complete!**

---

## Basic Concepts

### What Gets Stored?

When you index a repository, the tool extracts and stores:

| Data | Description | Example |
|------|-------------|---------|
| **Metadata** | Name, description, stars, language | "Textualize/rich", 55000 stars |
| **Technical Domain** | What kind of tool it is | cli-terminal/output-formatting |
| **Vertical Domain** | What industry it serves | finance, health, general |
| **Capabilities** | What it can do (verb phrases) | "renders_tables", "formats_output" |

### The Two Taxonomies

#### Technical Domains (How It Works)

```
cli-terminal/          # Command-line tools
  argument-parsing     # Parse command arguments
  output-formatting    # Format terminal output
  tui-frameworks       # Terminal UI frameworks

web/                   # Web development
  http-clients         # Make HTTP requests
  scraping             # Scrape web pages
  frameworks-light     # Lightweight web frameworks
  browser-automation   # Automate browsers

data/                  # Data processing
  transformation       # Transform data
  visualization        # Visualize data
  databases-light      # Lightweight databases

ai-ml/                 # AI/ML applications
  llm-orchestration    # Orchestrate LLM calls
  agents               # AI agents
  rag                  # Retrieval-augmented generation
  multimodal/          # Multiple modalities
    vision             # Image understanding
    audio              # Audio processing
    video              # Video processing

devtools/              # Developer tools
  testing-light        # Testing frameworks
  linting              # Code linting
  git-tools            # Git utilities
```

#### Vertical Domains (What Industry)

```
finance/               # Financial applications
  trading              # Trading systems
  crypto               # Cryptocurrency
  personal-finance     # Personal finance

health/                # Health applications
  fitness              # Fitness apps
  bioinformatics       # Bioinformatics
  medical-apps         # Medical applications

science/               # Scientific tools
  physics              # Physics simulations
  chemistry            # Chemistry tools
  research-tools       # Research utilities

education/             # Educational tools
gaming/                # Game development
media/                 # Media processing
  audio                # Audio processing
  video                # Video processing
  image                # Image processing
productivity/          # Productivity tools
social/                # Social applications
general/               # No specific vertical
```

### Extraction Layers

| Layer | What It Does | Cost | Requires |
|-------|--------------|------|----------|
| **Layer 1: Domain** | Maps to taxonomy | Free | Nothing |
| **Layer 2: Semantic** | Extracts capabilities | ~$0.005/repo | API key |
| **Layer 3: Interface** | Extracts inputs/outputs | Free | (Planned) |

---

## Command Reference

### Overview

```bash
python src/indexer/indexer.py <command> [options]
```

### Commands

#### `index` - Index a Single Repository

```bash
python src/indexer/indexer.py index <owner/repo> [options]
```

**Arguments:**
- `<owner/repo>` - Repository in "owner/name" format (e.g., "Textualize/rich")

**Options:**
- `--skip-semantic` - Skip LLM extraction (free, faster)
- `--provider <name>` - LLM provider: "anthropic" or "openai"

**Examples:**
```bash
# Index with domain extraction only (free)
python src/indexer/indexer.py index facebook/react --skip-semantic

# Index with full semantic extraction
python src/indexer/indexer.py index facebook/react

# Use OpenAI instead of Anthropic
python src/indexer/indexer.py index facebook/react --provider openai
```

#### `batch` - Index Multiple Repositories

```bash
python src/indexer/indexer.py batch <file> [options]
```

**Arguments:**
- `<file>` - Path to file with repository list (one per line)

**Options:**
- `--skip-semantic` - Skip LLM extraction for all repos
- `--provider <name>` - LLM provider: "anthropic" or "openai"
- `--budget <dollars>` - Maximum dollars to spend on LLM
- `--max-llm <number>` - Maximum repos to LLM-extract
- `--min-stars <number>` - Only LLM-extract repos with >= N stars
- `--dry-run` - Show cost estimate without running

**Examples:**
```bash
# Index all repos without LLM (free)
python src/indexer/indexer.py batch repos.txt --skip-semantic

# Index with $1 budget
python src/indexer/indexer.py batch repos.txt --budget 1.0

# Only full extraction for popular repos
python src/indexer/indexer.py batch repos.txt --min-stars 5000

# See cost estimate first
python src/indexer/indexer.py batch repos.txt --dry-run
```

#### `search` - Search Indexed Repositories

```bash
python src/indexer/indexer.py search <query> [options]
```

**Arguments:**
- `<query>` - Search term (matches name, description, summary)

**Options:**
- `--limit <number>` - Maximum results (default: 10)

**Examples:**
```bash
# Search by keyword
python src/indexer/indexer.py search "terminal"

# Search by domain
python src/indexer/indexer.py search "ai-ml"

# Limit results
python src/indexer/indexer.py search "web" --limit 5
```

#### `stats` - Show Database Statistics

```bash
python src/indexer/indexer.py stats
```

**Output:**
```
Database Statistics:
  repos: 17
  repos_complete: 5
  capabilities: 25
  technical_domains: 37
  vertical_domains: 21
```

---

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# Copy template
cp .env.example .env

# Edit with your keys
notepad .env   # Windows
nano .env      # Mac/Linux
```

### Available Variables

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `GITHUB_TOKEN` | No | GitHub API token for higher rate limits | `ghp_xxxx...` |
| `ANTHROPIC_API_KEY` | For LLM | Claude API key | `sk-ant-xxxx...` |
| `OPENAI_API_KEY` | For LLM | OpenAI API key | `sk-xxxx...` |
| `LLM_PROVIDER` | No | Default provider ("anthropic" or "openai") | `anthropic` |

### Getting API Keys

#### GitHub Token (Recommended)

1. Go to https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Name: "capability-index"
4. Scope: Check `public_repo`
5. Click "Generate token"
6. Copy and save immediately (you won't see it again)

#### Anthropic API Key

1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Go to "API Keys"
4. Click "Create Key"
5. Copy the key

#### OpenAI API Key

1. Go to https://platform.openai.com/
2. Sign up or log in
3. Go to "API Keys"
4. Click "Create new secret key"
5. Copy the key

---

## Cost Management

### Understanding Costs

| Operation | Cost | When It Happens |
|-----------|------|-----------------|
| GitHub API calls | Free | Always |
| Domain extraction | Free | Always |
| Semantic extraction | ~$0.005/repo | When LLM is used |

### Cost Control Options

#### 1. Skip Semantic Extraction (Free Mode)

```bash
python src/indexer/indexer.py batch repos.txt --skip-semantic
```
- All repos get indexed with domain tags
- No capabilities extracted
- $0 cost

#### 2. Budget Limit

```bash
python src/indexer/indexer.py batch repos.txt --budget 1.0
```
- Stops LLM calls after spending ~$1
- Remaining repos still indexed (without capabilities)

#### 3. Call Limit

```bash
python src/indexer/indexer.py batch repos.txt --max-llm 20
```
- Only first 20 repos get LLM extraction
- Rest indexed without capabilities

#### 4. Star Threshold

```bash
python src/indexer/indexer.py batch repos.txt --min-stars 1000
```
- Only repos with 1000+ stars get LLM extraction
- Prioritizes popular, well-maintained repos

#### 5. Dry Run

```bash
python src/indexer/indexer.py batch repos.txt --dry-run
```
- Shows cost estimate
- Spends $0
- Run before any batch operation

### Cost Estimation

| Provider | Cost per Repo | 100 Repos | 1000 Repos |
|----------|---------------|-----------|------------|
| Anthropic (Claude) | $0.005 | $0.50 | $5.00 |
| OpenAI (GPT-4o-mini) | $0.002 | $0.20 | $2.00 |

---

## Best Practices

### 1. Always Dry Run First

Before any batch operation:
```bash
python src/indexer/indexer.py batch repos.txt --dry-run
```

### 2. Start Without LLM

For initial exploration:
```bash
python src/indexer/indexer.py batch repos.txt --skip-semantic
```

Then add semantic extraction to interesting repos:
```bash
python src/indexer/indexer.py index interesting/repo
```

### 3. Prioritize by Stars

Get the most value from your budget:
```bash
python src/indexer/indexer.py batch repos.txt --budget 1.0 --min-stars 500
```

### 4. Use GitHub Token

Avoid rate limiting:
```
GITHUB_TOKEN=ghp_your_token_here
```

### 5. Keep Repo Lists Organized

Create focused lists:
```
data/
  ai_tools.txt
  web_frameworks.txt
  cli_tools.txt
  my_favorites.txt
```

### 6. Back Up Your Database

```bash
# Windows
copy src\db\capability_index.db src\db\capability_index.backup.db

# Mac/Linux
cp src/db/capability_index.db src/db/capability_index.backup.db
```

---

## Advanced Usage

### Creating Repo Lists from GitHub Trending

1. Go to https://github.com/trending
2. Select language and time period
3. Copy repository names to a file

### Searching Multiple Terms

Run multiple searches:
```bash
python src/indexer/indexer.py search "terminal"
python src/indexer/indexer.py search "cli"
python src/indexer/indexer.py search "command"
```

### Viewing Raw Database

```bash
# If you have sqlite3 installed
sqlite3 src/db/capability_index.db

# List all repos
SELECT full_name, stars, extraction_status FROM repos ORDER BY stars DESC;

# List all capabilities
SELECT slug, name FROM capabilities;

# Find repos by domain
SELECT r.full_name, r.stars
FROM repos r
JOIN repo_technical_tags rt ON r.id = rt.repo_id
WHERE rt.domain_slug LIKE 'ai-ml%'
ORDER BY r.stars DESC;
```

### Resetting Everything

To start fresh:
```bash
python src/db/init_db.py --reset
```

**Warning:** This deletes all indexed data!

### Using Different Providers

Switch between Anthropic and OpenAI:

```bash
# Use OpenAI (cheaper)
python src/indexer/indexer.py index some/repo --provider openai

# Use Anthropic (default, higher quality)
python src/indexer/indexer.py index some/repo --provider anthropic
```

Or set default in `.env`:
```
LLM_PROVIDER=openai
```

---

## Next Steps

- Having issues? See [Troubleshooting](TROUBLESHOOTING.md)
- Want to understand the system? See [Architecture](ARCHITECTURE.md)
- Want to contribute? See [Developer Guide](DEVELOPER_GUIDE.md)
- Confused by terms? See [Glossary](GLOSSARY.md)
