"""
Main indexer - orchestrates GitHub fetching, domain extraction, and semantic extraction.

Usage:
    python indexer.py index owner/repo [--provider anthropic|openai]
    python indexer.py batch repos.txt [--provider anthropic|openai] [--budget 1.0] [--min-stars 100]
    python indexer.py search "query" --limit 10

Cost Controls:
    --budget DOLLARS     Stop LLM extraction after spending ~$X (default: unlimited)
    --max-llm N          Max repos to LLM-extract (default: unlimited)
    --min-stars N        Only LLM-extract repos with >= N stars (default: 0)
    --dry-run            Show cost estimate without spending
"""

import argparse
import os
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from indexer.github_client import GitHubClient, RepoData
from indexer.domain_extractor import DomainExtractor, DomainMatch
from indexer.semantic_extractor import SemanticExtractor, SemanticExtraction


# Paths
DB_PATH = Path(__file__).parent.parent / "db" / "capability_index.db"
ENV_PATH = Path(__file__).parent.parent.parent / ".env"

# Cost estimates per LLM call (conservative estimates)
COST_PER_CALL = {
    "anthropic": 0.005,  # ~$0.005 per repo (claude-sonnet)
    "openai": 0.002,     # ~$0.002 per repo (gpt-4o-mini)
}


def load_env():
    """Load environment variables from .env file."""
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text().splitlines():
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


class RepoIndexer:
    """Index GitHub repos into the capability database."""

    def __init__(
        self,
        llm_provider: str = "anthropic",
        budget: float | None = None,
        max_llm_calls: int | None = None,
        min_stars: int = 0,
    ):
        """
        Initialize indexer with cost controls.

        Args:
            llm_provider: "anthropic" or "openai"
            budget: Max dollars to spend on LLM calls (None = unlimited)
            max_llm_calls: Max number of LLM extractions (None = unlimited)
            min_stars: Only LLM-extract repos with >= this many stars
        """
        load_env()

        self.db = sqlite3.connect(DB_PATH)
        self.db.execute("PRAGMA foreign_keys = ON")

        self.github = GitHubClient()
        self.domain_extractor = DomainExtractor()

        # Cost controls
        self.budget = budget
        self.max_llm_calls = max_llm_calls
        self.min_stars = min_stars
        self.llm_calls_made = 0
        self.estimated_cost = 0.0
        self.provider = os.environ.get("LLM_PROVIDER", llm_provider)
        self.cost_per_call = COST_PER_CALL.get(self.provider, 0.005)

        # Semantic extractor (optional - may not have API keys)
        self.semantic_extractor = None
        try:
            self.semantic_extractor = SemanticExtractor(provider=self.provider)
            print(f"Semantic extraction enabled (provider: {self.provider})")
            if budget:
                print(f"  Budget: ${budget:.2f} (~{int(budget/self.cost_per_call)} repos)")
            if max_llm_calls:
                print(f"  Max LLM calls: {max_llm_calls}")
            if min_stars > 0:
                print(f"  Min stars for LLM: {min_stars}")
        except ValueError as e:
            print(f"Semantic extraction disabled: {e}")

    def index_repo(self, owner: str, name: str, skip_semantic: bool = False) -> int:
        """
        Index a single repository.

        Returns:
            repo_id in database
        """
        full_name = f"{owner}/{name}"
        print(f"\nIndexing {full_name}...")

        # Check if already indexed
        existing = self.db.execute(
            "SELECT id, extraction_status FROM repos WHERE full_name = ?",
            (full_name,)
        ).fetchone()

        if existing and existing[1] == "complete":
            print(f"  Already indexed (id={existing[0]})")
            return existing[0]

        # Fetch from GitHub
        print("  Fetching from GitHub...")
        try:
            repo_data = self.github.get_repo(owner, name)
            readme = self.github.get_readme(owner, name)
            file_tree = self.github.get_file_tree(owner, name, repo_data.default_branch)
        except Exception as e:
            print(f"  Failed to fetch: {e}")
            raise

        # Insert or update repo
        repo_id = self._upsert_repo(repo_data)
        print(f"  Repo id: {repo_id}")

        # Extract domains (Layer 1)
        print("  Extracting domains...")
        tech_domains, vert_domains = self.domain_extractor.extract(
            full_name=full_name,
            topics=repo_data.topics,
            description=repo_data.description,
            language=repo_data.language,
        )
        self._save_domains(repo_id, tech_domains, vert_domains)
        print(f"    Technical: {[d.slug for d in tech_domains]}")
        print(f"    Vertical: {[d.slug for d in vert_domains]}")

        # Extract semantics (Layer 2) with cost controls
        do_semantic = self.semantic_extractor and not skip_semantic
        skip_reason = None

        if do_semantic:
            # Check cost controls
            if self.budget and self.estimated_cost >= self.budget:
                skip_reason = f"budget exhausted (${self.estimated_cost:.2f}/${self.budget:.2f})"
                do_semantic = False
            elif self.max_llm_calls and self.llm_calls_made >= self.max_llm_calls:
                skip_reason = f"max LLM calls reached ({self.llm_calls_made}/{self.max_llm_calls})"
                do_semantic = False
            elif self.min_stars > 0 and repo_data.stars < self.min_stars:
                skip_reason = f"below star threshold ({repo_data.stars} < {self.min_stars})"
                do_semantic = False

        if do_semantic:
            print("  Extracting semantics (LLM)...")
            semantic = self.semantic_extractor.extract(
                repo_name=full_name,
                description=repo_data.description,
                readme=readme,
                file_tree=file_tree,
            )
            self._save_semantics(repo_id, semantic)
            print(f"    Capabilities: {semantic.capabilities}")
            print(f"    Summary: {semantic.summary}")

            # Track cost
            self.llm_calls_made += 1
            self.estimated_cost += self.cost_per_call
            print(f"    (LLM calls: {self.llm_calls_made}, est. cost: ${self.estimated_cost:.3f})")

            # Update repo summary
            if semantic.summary:
                self.db.execute(
                    "UPDATE repos SET summary = ? WHERE id = ?",
                    (semantic.summary, repo_id)
                )
        else:
            reason = skip_reason or "disabled or --skip-semantic"
            print(f"  Skipping semantic extraction ({reason})")

        # Mark as complete
        status = "complete" if do_semantic else "partial"
        self.db.execute(
            "UPDATE repos SET extraction_status = ? WHERE id = ?",
            (status, repo_id)
        )
        self.db.commit()

        print(f"  Done! Status: {status}")
        return repo_id

    def _upsert_repo(self, repo: RepoData) -> int:
        """Insert or update repo, return id."""
        self.db.execute("""
            INSERT INTO repos (
                github_id, full_name, owner, name, description, url,
                homepage_url, language, license, stars, forks, open_issues,
                last_commit_at, created_at, indexed_at, extraction_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')
            ON CONFLICT(full_name) DO UPDATE SET
                stars = excluded.stars,
                forks = excluded.forks,
                open_issues = excluded.open_issues,
                last_commit_at = excluded.last_commit_at,
                indexed_at = excluded.indexed_at
        """, (
            repo.github_id, repo.full_name, repo.owner, repo.name,
            repo.description, repo.url, repo.homepage_url, repo.language,
            repo.license, repo.stars, repo.forks, repo.open_issues,
            repo.last_commit_at, repo.created_at, datetime.now()
        ))
        self.db.commit()

        return self.db.execute(
            "SELECT id FROM repos WHERE full_name = ?",
            (repo.full_name,)
        ).fetchone()[0]

    def _save_domains(
        self,
        repo_id: int,
        tech: list[DomainMatch],
        vert: list[DomainMatch]
    ):
        """Save domain tags for repo."""
        # Clear existing
        self.db.execute("DELETE FROM repo_technical_tags WHERE repo_id = ?", (repo_id,))
        self.db.execute("DELETE FROM repo_vertical_tags WHERE repo_id = ?", (repo_id,))

        # Insert technical domains
        for d in tech:
            # Check domain exists in taxonomy
            exists = self.db.execute(
                "SELECT 1 FROM technical_domains WHERE slug = ?", (d.slug,)
            ).fetchone()
            if exists:
                self.db.execute(
                    "INSERT INTO repo_technical_tags (repo_id, domain_slug, confidence, source) VALUES (?, ?, ?, ?)",
                    (repo_id, d.slug, d.confidence, d.source)
                )

        # Insert vertical domains
        for d in vert:
            exists = self.db.execute(
                "SELECT 1 FROM vertical_domains WHERE slug = ?", (d.slug,)
            ).fetchone()
            if exists:
                self.db.execute(
                    "INSERT INTO repo_vertical_tags (repo_id, domain_slug, confidence, source) VALUES (?, ?, ?, ?)",
                    (repo_id, d.slug, d.confidence, d.source)
                )

        self.db.commit()

    def _save_semantics(self, repo_id: int, semantic: SemanticExtraction):
        """Save semantic capabilities for repo."""
        # Clear existing
        self.db.execute("DELETE FROM repo_capabilities WHERE repo_id = ?", (repo_id,))

        for cap_slug in semantic.capabilities:
            # Normalize slug
            cap_slug = cap_slug.lower().replace(" ", "_").replace("-", "_")

            # Insert capability if not exists
            self.db.execute(
                "INSERT OR IGNORE INTO capabilities (slug, name) VALUES (?, ?)",
                (cap_slug, cap_slug.replace("_", " ").title())
            )

            # Get capability id
            cap_id = self.db.execute(
                "SELECT id FROM capabilities WHERE slug = ?", (cap_slug,)
            ).fetchone()[0]

            # Link to repo
            self.db.execute(
                "INSERT OR IGNORE INTO repo_capabilities (repo_id, capability_id, confidence) VALUES (?, ?, ?)",
                (repo_id, cap_id, 1.0)
            )

        self.db.commit()

    def index_batch(self, repo_list: list[str], skip_semantic: bool = False):
        """Index multiple repos from a list of owner/name strings."""
        # Filter out comments and blank lines before counting
        repo_list = [r.strip() for r in repo_list if r.strip() and not r.startswith("#")]
        print(f"Indexing {len(repo_list)} repos...")

        success = 0
        failed = []

        for repo in repo_list:
            if "/" not in repo:
                print(f"Skipping invalid: {repo}")
                continue

            owner, name = repo.split("/", 1)
            try:
                self.index_repo(owner, name, skip_semantic=skip_semantic)
                success += 1
            except Exception as e:
                print(f"  FAILED: {e}")
                failed.append(repo)

        print(f"\n{'='*40}")
        print(f"Indexed: {success}/{len(repo_list)}")
        if failed:
            print(f"Failed: {failed}")

    def search(self, query: str, limit: int = 10) -> list[dict]:
        """Simple search by name/description and domain tags."""
        results = self.db.execute("""
            SELECT r.full_name, r.description, r.stars, r.language,
                   GROUP_CONCAT(DISTINCT rt.domain_slug) as tech_domains,
                   GROUP_CONCAT(DISTINCT rv.domain_slug) as vert_domains
            FROM repos r
            LEFT JOIN repo_technical_tags rt ON r.id = rt.repo_id
            LEFT JOIN repo_vertical_tags rv ON r.id = rv.repo_id
            WHERE r.full_name LIKE ? OR r.description LIKE ? OR r.summary LIKE ?
               OR rt.domain_slug LIKE ? OR rv.domain_slug LIKE ?
            GROUP BY r.id
            ORDER BY r.stars DESC
            LIMIT ?
        """, (f"%{query}%", f"%{query}%", f"%{query}%", f"%{query}%", f"%{query}%", limit)).fetchall()

        return [
            {
                "full_name": r[0],
                "description": r[1],
                "stars": r[2],
                "language": r[3],
                "technical_domains": r[4].split(",") if r[4] else [],
                "vertical_domains": r[5].split(",") if r[5] else [],
            }
            for r in results
        ]

    def stats(self) -> dict:
        """Get database statistics."""
        return {
            "repos": self.db.execute("SELECT COUNT(*) FROM repos").fetchone()[0],
            "repos_complete": self.db.execute(
                "SELECT COUNT(*) FROM repos WHERE extraction_status = 'complete'"
            ).fetchone()[0],
            "capabilities": self.db.execute("SELECT COUNT(*) FROM capabilities").fetchone()[0],
            "technical_domains": self.db.execute("SELECT COUNT(*) FROM technical_domains").fetchone()[0],
            "vertical_domains": self.db.execute("SELECT COUNT(*) FROM vertical_domains").fetchone()[0],
        }


def main():
    parser = argparse.ArgumentParser(description="Index GitHub repos into capability database")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # index command
    index_parser = subparsers.add_parser("index", help="Index a single repo")
    index_parser.add_argument("repo", help="Repository (owner/name)")
    index_parser.add_argument("--provider", default="anthropic", help="LLM provider")
    index_parser.add_argument("--skip-semantic", action="store_true", help="Skip LLM extraction")

    # batch command
    batch_parser = subparsers.add_parser("batch", help="Index repos from file")
    batch_parser.add_argument("file", help="File with repo list (one per line)")
    batch_parser.add_argument("--provider", default="anthropic", help="LLM provider")
    batch_parser.add_argument("--skip-semantic", action="store_true", help="Skip LLM extraction")
    batch_parser.add_argument("--budget", type=float, help="Max dollars to spend on LLM (e.g., 1.0)")
    batch_parser.add_argument("--max-llm", type=int, help="Max repos to LLM-extract")
    batch_parser.add_argument("--min-stars", type=int, default=0, help="Only LLM-extract repos with >= N stars")
    batch_parser.add_argument("--dry-run", action="store_true", help="Show cost estimate only")

    # search command
    search_parser = subparsers.add_parser("search", help="Search indexed repos")
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument("--limit", type=int, default=10, help="Max results")

    # stats command
    subparsers.add_parser("stats", help="Show database statistics")

    args = parser.parse_args()

    # Build indexer with appropriate options
    provider = getattr(args, "provider", "anthropic")
    budget = getattr(args, "budget", None)
    max_llm = getattr(args, "max_llm", None)
    min_stars = getattr(args, "min_stars", 0)

    if args.command == "index":
        indexer = RepoIndexer(llm_provider=provider)
        owner, name = args.repo.split("/", 1)
        indexer.index_repo(owner, name, skip_semantic=args.skip_semantic)

    elif args.command == "batch":
        # Handle dry-run mode
        if args.dry_run:
            repos = [r.strip() for r in Path(args.file).read_text().splitlines()
                     if r.strip() and not r.startswith("#") and "/" in r]
            cost_per_call = COST_PER_CALL.get(provider, 0.005)
            total_cost = len(repos) * cost_per_call

            print(f"\n=== DRY RUN ESTIMATE ===")
            print(f"Repos in file: {len(repos)}")
            print(f"Provider: {provider} (${cost_per_call:.3f}/repo)")
            print(f"Estimated total cost: ${total_cost:.2f}")

            if budget:
                repos_in_budget = int(budget / cost_per_call)
                print(f"\nWith --budget {budget}:")
                print(f"  Max repos to LLM-extract: {repos_in_budget}")
                print(f"  Actual cost: ${min(total_cost, budget):.2f}")

            if max_llm:
                print(f"\nWith --max-llm {max_llm}:")
                print(f"  Actual cost: ${min(len(repos), max_llm) * cost_per_call:.2f}")

            print(f"\nTo run for real, remove --dry-run")
            return

        indexer = RepoIndexer(
            llm_provider=provider,
            budget=budget,
            max_llm_calls=max_llm,
            min_stars=min_stars,
        )
        repos = Path(args.file).read_text().splitlines()
        indexer.index_batch(repos, skip_semantic=args.skip_semantic)

        # Print final cost summary
        print(f"\n=== COST SUMMARY ===")
        print(f"LLM calls made: {indexer.llm_calls_made}")
        print(f"Estimated cost: ${indexer.estimated_cost:.3f}")

    elif args.command == "search":
        indexer = RepoIndexer(llm_provider=provider)
        results = indexer.search(args.query, args.limit)
        for r in results:
            print(f"\n{r['full_name']} ({r['stars']} stars)")
            # Encode to ASCII to avoid UnicodeEncodeError on Windows
            desc = (r['description'] or '').encode('ascii', 'replace').decode('ascii')
            print(f"  {desc}")
            print(f"  Tech: {r['technical_domains']}")
            print(f"  Vert: {r['vertical_domains']}")

    elif args.command == "stats":
        indexer = RepoIndexer(llm_provider=provider)
        stats = indexer.stats()
        print("\nDatabase Statistics:")
        for k, v in stats.items():
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
