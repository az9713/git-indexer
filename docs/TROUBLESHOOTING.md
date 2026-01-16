# Troubleshooting Guide

> Solutions to common problems when using Capability Index.

---

## Table of Contents

1. [Installation Issues](#installation-issues)
2. [Database Issues](#database-issues)
3. [GitHub API Issues](#github-api-issues)
4. [LLM/API Key Issues](#llmapi-key-issues)
5. [Search Issues](#search-issues)
6. [Performance Issues](#performance-issues)
7. [Windows-Specific Issues](#windows-specific-issues)
8. [Mac/Linux-Specific Issues](#maclinux-specific-issues)

---

## Installation Issues

### Problem: "python is not recognized as a command"

**Symptoms:**
```
'python' is not recognized as an internal or external command
```

**Cause:** Python is not in your system PATH.

**Solutions:**

**Windows:**
1. Reinstall Python from https://www.python.org/downloads/
2. **Check "Add Python to PATH"** during installation
3. Restart your terminal

**Alternative:** Try `python3` instead of `python`:
```bash
python3 --version
```

**Mac:**
```bash
# Install with Homebrew
brew install python@3.11

# Or use python3
python3 --version
```

**Linux:**
```bash
sudo apt install python3.11
python3 --version
```

---

### Problem: "No module named 'indexer'"

**Symptoms:**
```
ModuleNotFoundError: No module named 'indexer'
```

**Cause:** Running from wrong directory.

**Solution:** Always run from project root:
```bash
# Correct
cd /path/to/capability-index
python src/indexer/indexer.py index owner/repo

# Wrong - running from src/ directory
cd /path/to/capability-index/src
python indexer/indexer.py index owner/repo  # This will fail
```

---

### Problem: Python version too old

**Symptoms:**
```
SyntaxError: invalid syntax
```
or
```
TypeError: unsupported operand type(s) for |: 'type' and 'NoneType'
```

**Cause:** Python 3.9 or older doesn't support `|` union syntax.

**Solution:** Upgrade to Python 3.10 or higher:
```bash
python --version  # Check current version

# If below 3.10, upgrade
```

---

## Database Issues

### Problem: "no such table: repos"

**Symptoms:**
```
sqlite3.OperationalError: no such table: repos
```

**Cause:** Database not initialized.

**Solution:** Initialize the database:
```bash
python src/db/init_db.py
```

---

### Problem: Database is corrupted

**Symptoms:**
- Strange errors when querying
- "database disk image is malformed"

**Solution:** Reset the database:
```bash
python src/db/init_db.py --reset
```

**Warning:** This deletes all indexed data!

---

### Problem: "database is locked"

**Symptoms:**
```
sqlite3.OperationalError: database is locked
```

**Cause:** Another process is using the database.

**Solutions:**

1. **Close other instances** of the indexer
2. **Check for zombie processes:**
   ```bash
   # Windows
   tasklist | findstr python

   # Mac/Linux
   ps aux | grep python
   ```
3. **Restart your terminal**
4. **If still locked, copy the database:**
   ```bash
   cp src/db/capability_index.db src/db/capability_index_backup.db
   rm src/db/capability_index.db
   cp src/db/capability_index_backup.db src/db/capability_index.db
   ```

---

### Problem: Want to start fresh

**Solution:**
```bash
python src/db/init_db.py --reset
```

Or manually delete and recreate:
```bash
# Windows
del src\db\capability_index.db
python src\db\init_db.py

# Mac/Linux
rm src/db/capability_index.db
python src/db/init_db.py
```

---

## GitHub API Issues

### Problem: "Rate limited"

**Symptoms:**
```
RuntimeError: Rate limited until 1704067200
```
or
```
HTTP Error 403: rate limit exceeded
```

**Cause:** GitHub limits unauthenticated requests to 60/hour.

**Solutions:**

**1. Add GitHub token (recommended):**
```bash
# Create .env file
cp .env.example .env

# Edit and add your token
GITHUB_TOKEN=ghp_your_token_here
```

Get a token at: https://github.com/settings/tokens

**2. Wait for reset:**
The error message shows when the limit resets. Wait until then.

---

### Problem: "Repository not found"

**Symptoms:**
```
ValueError: Repository not found
```

**Causes:**
1. Repository doesn't exist
2. Repository is private
3. Typo in owner/repo name

**Solutions:**

1. **Verify the repository exists:**
   - Go to `https://github.com/owner/repo`
   - Make sure it loads

2. **Check for typos:**
   ```bash
   # Wrong
   python src/indexer/indexer.py index textualise/rich  # Typo!

   # Correct
   python src/indexer/indexer.py index Textualize/rich
   ```

3. **Private repos require token:**
   - Add `GITHUB_TOKEN` to `.env`
   - Token needs `repo` scope for private repos

---

### Problem: "HTTP Error 403"

**Symptoms:**
```
urllib.error.HTTPError: HTTP Error 403: Forbidden
```

**Causes:**
1. Rate limited (see above)
2. Token doesn't have required permissions
3. Repository access denied

**Solutions:**

1. **Check rate limit status:**
   - Look at the error message for reset time

2. **Verify token permissions:**
   - Go to https://github.com/settings/tokens
   - Check your token has `public_repo` scope

---

## LLM/API Key Issues

### Problem: "ANTHROPIC_API_KEY not set"

**Symptoms:**
```
ValueError: ANTHROPIC_API_KEY not set in environment
```

**Cause:** API key not configured.

**Solutions:**

**1. Create .env file:**
```bash
cp .env.example .env
```

**2. Add your API key:**
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

**3. Or use OpenAI instead:**
```
OPENAI_API_KEY=sk-your-key-here
LLM_PROVIDER=openai
```

**4. Or skip semantic extraction:**
```bash
python src/indexer/indexer.py index owner/repo --skip-semantic
```

---

### Problem: "Invalid API key"

**Symptoms:**
```
Error 401: Invalid API key
```

**Causes:**
1. API key is wrong
2. API key was revoked
3. Copy/paste error (extra spaces)

**Solutions:**

1. **Verify the key:**
   - Anthropic: https://console.anthropic.com/
   - OpenAI: https://platform.openai.com/api-keys

2. **Check for whitespace:**
   ```
   # Wrong (has spaces)
   ANTHROPIC_API_KEY= sk-ant-xxx

   # Correct
   ANTHROPIC_API_KEY=sk-ant-xxx
   ```

3. **Generate a new key** if needed

---

### Problem: "Quota exceeded" or "Insufficient funds"

**Symptoms:**
```
Error 429: Rate limit exceeded
Error 402: Insufficient quota
```

**Cause:** You've hit your API spending limit.

**Solutions:**

1. **Check your usage:**
   - Anthropic: https://console.anthropic.com/settings/usage
   - OpenAI: https://platform.openai.com/usage

2. **Add payment method** or **increase limits**

3. **Use cheaper provider:**
   ```bash
   python src/indexer/indexer.py index owner/repo --provider openai
   ```

4. **Use budget controls:**
   ```bash
   python src/indexer/indexer.py batch repos.txt --budget 1.0
   ```

---

### Problem: LLM returns garbage

**Symptoms:**
- Capabilities are empty
- Summary doesn't make sense
- JSON parse errors

**Causes:**
1. README is very short or missing
2. Repository is not a typical software project
3. LLM had a bad response

**Solutions:**

1. **Check the repository:**
   - Does it have a README?
   - Is the README in English?

2. **Re-index the repository:**
   ```bash
   python src/indexer/indexer.py index owner/repo
   ```

3. **Try different provider:**
   ```bash
   python src/indexer/indexer.py index owner/repo --provider openai
   ```

---

## Search Issues

### Problem: Search returns nothing

**Symptoms:**
```bash
python src/indexer/indexer.py search "something"
# (no output)
```

**Causes:**
1. No repos indexed
2. Search term doesn't match anything
3. Wrong search syntax

**Solutions:**

1. **Check if you have repos:**
   ```bash
   python src/indexer/indexer.py stats
   ```

2. **Try broader search:**
   ```bash
   # Instead of specific term
   python src/indexer/indexer.py search "cli"

   # Or search by domain
   python src/indexer/indexer.py search "ai-ml"
   ```

3. **Index some repos first:**
   ```bash
   python src/indexer/indexer.py batch data/sample_repos.txt --skip-semantic
   ```

---

### Problem: Search is slow

**Cause:** Large database without indexes (unlikely with current schema).

**Solution:** The schema includes indexes. If still slow:
```bash
# Reset and reinitialize
python src/db/init_db.py --reset
# Then re-index your repos
```

---

## Performance Issues

### Problem: Indexing is very slow

**Causes:**
1. GitHub rate limiting (60 requests/hour without token)
2. LLM extraction takes time
3. Network issues

**Solutions:**

1. **Add GitHub token:**
   - Increases limit to 5000/hour
   - Add `GITHUB_TOKEN` to `.env`

2. **Skip semantic extraction for bulk indexing:**
   ```bash
   python src/indexer/indexer.py batch repos.txt --skip-semantic
   ```

3. **Check your network connection**

---

### Problem: High memory usage

**Cause:** Very large README files or batch sizes.

**Solutions:**

1. **Process in smaller batches:**
   - Split large repo lists into smaller files
   - Run multiple batch commands

2. **READMEs are truncated** automatically to 4000 chars

---

## Windows-Specific Issues

### Problem: Unicode errors

**Symptoms:**
```
UnicodeEncodeError: 'charmap' codec can't encode character
```

**Cause:** Windows terminal doesn't support some Unicode characters.

**Solutions:**

1. **This should be fixed** in the current code
2. **If you see it, set encoding:**
   ```bash
   set PYTHONIOENCODING=utf-8
   python src/indexer/indexer.py ...
   ```

---

### Problem: Path issues with backslashes

**Symptoms:**
```
FileNotFoundError: [Errno 2] No such file or directory
```

**Solution:** Use forward slashes or raw strings:
```bash
# Forward slashes work on Windows
python src/indexer/indexer.py batch data/sample_repos.txt

# Or double backslashes
python src/indexer/indexer.py batch data\\sample_repos.txt
```

---

### Problem: "Permission denied" errors

**Cause:** File is open in another program.

**Solutions:**

1. Close any programs that might have the file open
2. Close VS Code or your editor
3. Run terminal as Administrator (if needed)

---

## Mac/Linux-Specific Issues

### Problem: "Permission denied" when running scripts

**Symptoms:**
```
bash: ./script.py: Permission denied
```

**Solution:** Use `python` command:
```bash
# Instead of
./src/indexer/indexer.py

# Use
python src/indexer/indexer.py
```

Or make executable:
```bash
chmod +x src/indexer/indexer.py
```

---

### Problem: Wrong Python version used

**Symptoms:**
```
python --version
# Shows Python 2.x
```

**Solution:** Use `python3` explicitly:
```bash
python3 src/db/init_db.py
python3 src/indexer/indexer.py index owner/repo
```

Or create an alias:
```bash
# Add to ~/.bashrc or ~/.zshrc
alias python=python3
```

---

## Still Stuck?

### Getting More Information

1. **Add verbose output:**
   - Many errors include helpful messages
   - Read the full error traceback

2. **Check the database:**
   ```bash
   sqlite3 src/db/capability_index.db
   .tables
   SELECT * FROM repos LIMIT 5;
   ```

3. **Check your environment:**
   ```bash
   python --version
   echo $GITHUB_TOKEN      # Mac/Linux
   echo %GITHUB_TOKEN%     # Windows
   ```

### Asking for Help

When asking for help, include:

1. **Exact error message** (full traceback)
2. **Command you ran**
3. **Python version** (`python --version`)
4. **Operating system**
5. **What you've already tried**

---

## Quick Reference: Error → Solution

| Error | Quick Solution |
|-------|----------------|
| `python not recognized` | Reinstall Python, check PATH |
| `No module named 'indexer'` | Run from project root |
| `no such table: repos` | Run `python src/db/init_db.py` |
| `Rate limited` | Add GITHUB_TOKEN to .env |
| `Repository not found` | Check spelling, verify repo exists |
| `API key not set` | Create .env, add keys |
| `Invalid API key` | Check key, regenerate if needed |
| `UnicodeEncodeError` | Set PYTHONIOENCODING=utf-8 |
| `database is locked` | Close other processes |
