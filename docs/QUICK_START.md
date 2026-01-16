# Quick Start Guide

> 10 hands-on tutorials to get you productive with Capability Index in 30 minutes.

---

## Before You Start

### What You Need

1. **Python 3.10 or higher**
   - Check your version: `python --version`
   - Download from: https://www.python.org/downloads/

2. **A terminal/command prompt**
   - Windows: Press `Win + R`, type `cmd`, press Enter
   - Mac: Press `Cmd + Space`, type `terminal`, press Enter
   - Linux: Press `Ctrl + Alt + T`

3. **The project files**
   - You should have a folder called `software_YT_moment_a16z` (or similar)
   - Open your terminal and navigate to this folder:
   ```bash
   cd path/to/software_YT_moment_a16z
   ```

### Verify Your Setup

Run this command to check everything is working:

```bash
python --version
```

You should see `Python 3.10.x` or higher. If not, install Python first.

---

## Tutorial 1: Initialize the Database (2 minutes)

**Goal:** Create an empty database ready to store repository information.

### What You'll Learn
- How to set up the database
- What the taxonomy is

### Steps

**Step 1:** Open your terminal and navigate to the project folder:
```bash
cd path/to/software_YT_moment_a16z
```

**Step 2:** Run the initialization script:
```bash
python src/db/init_db.py
```

**Step 3:** You should see output like this:
```
Initializing database: ...\capability_index.db
Creating schema...
Seeding technical domains...
Seeding vertical domains...

Database initialized:
  - Technical domains: 37
  - Vertical domains: 21
  - Location: ...\capability_index.db

Technical Domains:
----------------------------------------
ai-ml
  ai-ml/agents
  ai-ml/embeddings
  ...
```

### What Just Happened?

1. A new file `src/db/capability_index.db` was created (this is your database)
2. The database was populated with a **taxonomy** - a list of categories:
   - **Technical domains**: What kind of tool it is (CLI, web, data, AI, etc.)
   - **Vertical domains**: What industry it serves (finance, health, science, etc.)

### Success Criteria

A file exists at `src/db/capability_index.db`

---

## Tutorial 2: Index Your First Repository (3 minutes)

**Goal:** Add a GitHub repository to your database.

### What You'll Learn
- How to index a single repository
- What information gets extracted

### Steps

**Step 1:** Run the indexer with a popular repository:
```bash
python src/indexer/indexer.py index Textualize/rich --skip-semantic
```

**Understanding the command:**
- `index` - the action (add a repo to database)
- `Textualize/rich` - the repository (owner/name format)
- `--skip-semantic` - skip the expensive LLM step (we'll try that later)

**Step 2:** You should see output like this:
```
Semantic extraction enabled (provider: anthropic)

Indexing Textualize/rich...
  Fetching from GitHub...
  Repo id: 1
  Extracting domains...
    Technical: ['cli-terminal/output-formatting', 'cli-terminal', 'cli-terminal/tui-frameworks']
    Vertical: ['general']
  Skipping semantic extraction (disabled or --skip-semantic)
  Done! Status: partial
```

### What Just Happened?

1. The tool fetched information about `Textualize/rich` from GitHub
2. It analyzed the repository and determined:
   - It's a **CLI/terminal output formatting** tool
   - It doesn't serve a specific industry (general purpose)
3. The information was saved to your database

### Success Criteria

The command completes without errors and shows "Done! Status: partial"

---

## Tutorial 3: Search Your Index (2 minutes)

**Goal:** Find repositories you've indexed.

### What You'll Learn
- How to search the database
- What search results look like

### Steps

**Step 1:** Search for "terminal":
```bash
python src/indexer/indexer.py search "terminal"
```

**Step 2:** You should see:
```
Textualize/rich (55133 stars)
  Rich is a Python library for rich text and beautiful formatting in the terminal.
  Tech: ['cli-terminal', 'cli-terminal/output-formatting', 'cli-terminal/tui-frameworks']
  Vert: ['general']
```

**Step 3:** Try searching for something that doesn't exist:
```bash
python src/indexer/indexer.py search "finance"
```

You should see no results (because we haven't indexed any finance repos yet).

### What Just Happened?

The search looked through:
- Repository names
- Descriptions
- Summaries

And returned matching results sorted by star count.

### Success Criteria

The search for "terminal" returns the `rich` repository.

---

## Tutorial 4: Index Multiple Repositories (3 minutes)

**Goal:** Index several repositories at once.

### What You'll Learn
- How to use batch indexing
- How to create a repo list file

### Steps

**Step 1:** Look at the sample repo list:
```bash
# Windows
type data\sample_repos.txt

# Mac/Linux
cat data/sample_repos.txt
```

You'll see a list of repositories, one per line.

**Step 2:** Run batch indexing (without LLM to keep it free):
```bash
python src/indexer/indexer.py batch data/sample_repos.txt --skip-semantic
```

**Step 3:** Watch as each repo is indexed:
```
Indexing Textualize/textual...
  Fetching from GitHub...
  Repo id: 2
  Extracting domains...
    Technical: ['cli-terminal/tui-frameworks', 'cli-terminal']
    Vertical: ['general']
  Done! Status: partial

Indexing pallets/click...
  Fetching from GitHub...
  ...
```

**Step 4:** Check how many repos you now have:
```bash
python src/indexer/indexer.py stats
```

You should see something like:
```
Database Statistics:
  repos: 17
  repos_complete: 0
  capabilities: 0
  technical_domains: 37
  vertical_domains: 21
```

### What Just Happened?

1. The tool read `data/sample_repos.txt`
2. For each repository, it fetched data from GitHub and extracted domains
3. All repositories are now searchable in your database

### Success Criteria

Running `stats` shows multiple repos indexed.

---

## Tutorial 5: Check Cost Before Spending (2 minutes)

**Goal:** Estimate LLM costs before running.

### What You'll Learn
- How to use dry-run mode
- How to estimate costs

### Steps

**Step 1:** Run with `--dry-run`:
```bash
python src/indexer/indexer.py batch data/sample_repos.txt --dry-run
```

**Step 2:** You'll see a cost estimate:
```
=== DRY RUN ESTIMATE ===
Repos in file: 17
Provider: anthropic ($0.005/repo)
Estimated total cost: $0.09

To run for real, remove --dry-run
```

**Step 3:** Try with budget constraints:
```bash
python src/indexer/indexer.py batch data/sample_repos.txt --dry-run --budget 0.03
```

```
=== DRY RUN ESTIMATE ===
Repos in file: 17
Provider: anthropic ($0.005/repo)
Estimated total cost: $0.09

With --budget 0.03:
  Max repos to LLM-extract: 6
  Actual cost: $0.03

To run for real, remove --dry-run
```

### What Just Happened?

1. The tool counted how many repos would be processed
2. It calculated the estimated cost (based on LLM pricing)
3. It showed how budget limits would affect the run
4. **No money was spent** - this is just an estimate

### Success Criteria

You see a cost estimate without any actual indexing happening.

---

## Tutorial 6: Set Up API Keys (5 minutes)

**Goal:** Configure API keys for full functionality.

### What You'll Learn
- How to create a .env file
- How to get API keys

### Steps

**Step 1:** Create a `.env` file by copying the example:
```bash
# Windows
copy .env.example .env

# Mac/Linux
cp .env.example .env
```

**Step 2:** Open `.env` in a text editor:
- Windows: `notepad .env`
- Mac: `open -e .env`
- Or use any text editor you prefer

**Step 3:** The file looks like this:
```
# API Keys for Capability Index

# GitHub token (optional but recommended for higher rate limits)
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# LLM provider keys (at least one required for semantic extraction)
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Default LLM provider: "anthropic" or "openai"
LLM_PROVIDER=anthropic
```

**Step 4:** Get your API keys:

**For GitHub (optional but recommended):**
1. Go to https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Give it a name like "capability-index"
4. Select scope: `public_repo` (read public repos)
5. Click "Generate token"
6. Copy the token and paste it after `GITHUB_TOKEN=`

**For Anthropic (Claude):**
1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Go to API Keys
4. Create a new key
5. Copy and paste after `ANTHROPIC_API_KEY=`

**For OpenAI (GPT):**
1. Go to https://platform.openai.com/
2. Sign up or log in
3. Go to API Keys
4. Create a new key
5. Copy and paste after `OPENAI_API_KEY=`

**Step 5:** Save the file.

### What Just Happened?

You configured credentials that allow the tool to:
- Access GitHub API at higher rate limits
- Use LLM services for semantic extraction

### Important Security Note

**Never share your `.env` file or commit it to Git.** These are secret keys.

### Success Criteria

Your `.env` file has at least one LLM API key filled in.

---

## Tutorial 7: Run Full Semantic Extraction (3 minutes)

**Goal:** Use LLM to extract capabilities from a repository.

### What You'll Learn
- How semantic extraction works
- What capabilities look like

### Prerequisites
- You must have completed Tutorial 6 (API keys set up)

### Steps

**Step 1:** Index a single repo with full extraction:
```bash
python src/indexer/indexer.py index Textualize/rich
```

(Note: no `--skip-semantic` this time)

**Step 2:** You should see:
```
Semantic extraction enabled (provider: anthropic)

Indexing Textualize/rich...
  Fetching from GitHub...
  Repo id: 1
  Extracting domains...
    Technical: ['cli-terminal/output-formatting', 'cli-terminal', 'cli-terminal/tui-frameworks']
    Vertical: ['general']
  Extracting semantics (LLM)...
    Capabilities: ['renders_tables', 'displays_progress_bars', 'formats_terminal_output', 'highlights_syntax', 'renders_markdown']
    Summary: Terminal formatting library for rich text, tables, and progress bars
    (LLM calls: 1, est. cost: $0.005)
  Done! Status: complete
```

**Step 3:** Check your stats:
```bash
python src/indexer/indexer.py stats
```

```
Database Statistics:
  repos: 17
  repos_complete: 1        <- This changed!
  capabilities: 5          <- New capabilities extracted!
  ...
```

### What Just Happened?

1. The tool sent the README content to Claude (or GPT)
2. The LLM analyzed what the library does
3. It extracted **capabilities** (verb phrases like "renders_tables")
4. These are now stored in your database for semantic search

### Success Criteria

The output shows "Capabilities:" with actual verb phrases, and status is "complete".

---

## Tutorial 8: Use Budget Controls (3 minutes)

**Goal:** Limit spending during batch operations.

### What You'll Learn
- How to cap costs
- How to prioritize important repos

### Steps

**Step 1:** Run batch with a strict budget:
```bash
python src/indexer/indexer.py batch data/sample_repos.txt --budget 0.02
```

**Step 2:** Watch the output - after a few repos, you'll see:
```
Indexing some/repo...
  ...
  Skipping semantic extraction (budget exhausted ($0.020/$0.02))
  Done! Status: partial
```

**Step 3:** See the final cost summary:
```
=== COST SUMMARY ===
LLM calls made: 4
Estimated cost: $0.020
```

**Step 4:** Try prioritizing by stars:
```bash
python src/indexer/indexer.py batch data/sample_repos.txt --min-stars 10000
```

This only runs LLM extraction on repos with 10,000+ stars.

### What Just Happened?

The cost controls kicked in:
- `--budget 0.02` stopped LLM calls after spending ~$0.02
- `--min-stars 10000` skipped LLM for less popular repos
- **All repos still got indexed** (domain extraction is free)
- Only the expensive semantic extraction was limited

### Success Criteria

The cost summary shows spending stayed within your budget.

---

## Tutorial 9: Search by Domain (2 minutes)

**Goal:** Find all repositories in a specific category.

### What You'll Learn
- How domain-based discovery works
- The power of the taxonomy

### Steps

**Step 1:** Search for AI/ML tools:
```bash
python src/indexer/indexer.py search "ai-ml"
```

**Step 2:** Search for CLI tools:
```bash
python src/indexer/indexer.py search "cli-terminal"
```

**Step 3:** Search for web automation:
```bash
python src/indexer/indexer.py search "browser"
```

**Step 4:** Explore what you can search:

The taxonomy includes these technical domains:
- `cli-terminal` - Command-line tools
- `web` - Web development
- `data` - Data processing
- `ai-ml` - AI/ML applications
- `devtools` - Developer tools

And these vertical domains:
- `finance` - Financial applications
- `health` - Health applications
- `science` - Scientific tools

### What Just Happened?

You searched not just by name, but by **category**. This helps you discover tools even when you don't know their names.

### Success Criteria

Searches return relevant results grouped by domain.

---

## Tutorial 10: Create Your Own Repo List (5 minutes)

**Goal:** Build a custom collection of repositories to index.

### What You'll Learn
- How to create a repo list file
- How to find interesting repositories

### Steps

**Step 1:** Create a new file called `my_repos.txt` in the `data` folder:
```bash
# Windows
notepad data\my_repos.txt

# Mac/Linux
nano data/my_repos.txt
```

**Step 2:** Add repositories you're interested in. Format: `owner/name`, one per line:
```
# My custom repo list
# Lines starting with # are comments

# Python tools I use
psf/requests
pallets/flask

# JavaScript frameworks
vercel/next.js
facebook/react

# Tools I want to explore
facebookresearch/llama
openai/whisper
```

**Step 3:** Save the file.

**Step 4:** Check the cost estimate:
```bash
python src/indexer/indexer.py batch data/my_repos.txt --dry-run
```

**Step 5:** Index your custom list:
```bash
python src/indexer/indexer.py batch data/my_repos.txt --budget 0.05
```

**Step 6:** Search your new repos:
```bash
python src/indexer/indexer.py search "react"
```

### How to Find Interesting Repositories

1. **GitHub Trending**: https://github.com/trending
2. **Awesome Lists**: Search "awesome python" or "awesome javascript"
3. **Your starred repos**: Look at your own GitHub stars
4. **Topic pages**: https://github.com/topics/machine-learning

### What Just Happened?

You created a personalized collection of repositories and indexed them. This is the foundation for building your own capability database.

### Success Criteria

Your custom repos appear in search results.

---

## What's Next?

Congratulations! You've learned:

1. How to initialize the database
2. How to index single repositories
3. How to search your index
4. How to batch index multiple repos
5. How to estimate costs before spending
6. How to set up API keys
7. How to use full semantic extraction
8. How to control costs with budgets
9. How to search by domain
10. How to create custom repo lists

### Suggested Next Steps

1. **Read the full User Guide** - `docs/USER_GUIDE.md`
2. **Understand the architecture** - `docs/ARCHITECTURE.md`
3. **Explore the project ideas** - `docs/PROJECT_IDEAS.md`
4. **Build your own features** - `docs/DEVELOPER_GUIDE.md`

### Quick Reference

```bash
# Initialize database
python src/db/init_db.py

# Index one repo (free, domain only)
python src/indexer/indexer.py index owner/repo --skip-semantic

# Index one repo (full, needs API key)
python src/indexer/indexer.py index owner/repo

# Batch index with budget
python src/indexer/indexer.py batch repos.txt --budget 1.0

# Dry run (cost estimate)
python src/indexer/indexer.py batch repos.txt --dry-run

# Search
python src/indexer/indexer.py search "query"

# Statistics
python src/indexer/indexer.py stats

# Reset database
python src/db/init_db.py --reset
```

---

## Getting Help

- **Something doesn't work?** See [Troubleshooting](TROUBLESHOOTING.md)
- **Don't understand a term?** See [Glossary](GLOSSARY.md)
- **Want to modify the code?** See [Developer Guide](DEVELOPER_GUIDE.md)
