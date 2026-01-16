"""
Initialize the capability index database and seed taxonomies.

Usage:
    python init_db.py [--reset]

Options:
    --reset    Drop all tables and recreate (WARNING: deletes all data)
"""

import sqlite3
import sys
from pathlib import Path

# Paths
DB_DIR = Path(__file__).parent
DB_PATH = DB_DIR / "capability_index.db"
SCHEMA_PATH = DB_DIR / "schema.sql"


# ============================================
# TAXONOMY DATA
# ============================================

TECHNICAL_DOMAINS = [
    # Root domains (depth 0)
    ("cli-terminal", "CLI & Terminal", None, 0, "Command-line and terminal tools"),
    ("web", "Web", None, 0, "Web development tools"),
    ("data", "Data", None, 0, "Data processing and analysis"),
    ("ai-ml", "AI/ML Applications", None, 0, "AI and ML application layer (not training)"),
    ("devtools", "Developer Tools", None, 0, "Development utilities"),
    ("deployment-simple", "Simple Deployment", None, 0, "Easy deployment solutions"),
    ("utilities", "Utilities", None, 0, "General utilities"),

    # cli-terminal children (depth 1)
    ("cli-terminal/argument-parsing", "Argument Parsing", "cli-terminal", 1, "CLI argument parsing libraries"),
    ("cli-terminal/output-formatting", "Output Formatting", "cli-terminal", 1, "Terminal output formatting"),
    ("cli-terminal/tui-frameworks", "TUI Frameworks", "cli-terminal", 1, "Terminal UI frameworks"),

    # web children (depth 1)
    ("web/http-clients", "HTTP Clients", "web", 1, "HTTP client libraries"),
    ("web/scraping", "Web Scraping", "web", 1, "Web scraping tools"),
    ("web/frameworks-light", "Lightweight Frameworks", "web", 1, "Lightweight web frameworks"),
    ("web/browser-automation", "Browser Automation", "web", 1, "Browser automation tools"),
    ("web/static-sites", "Static Sites", "web", 1, "Static site generators"),

    # data children (depth 1)
    ("data/transformation", "Data Transformation", "data", 1, "Data transformation libraries"),
    ("data/visualization", "Data Visualization", "data", 1, "Data visualization tools"),
    ("data/databases-light", "Lightweight Databases", "data", 1, "Embedded and lightweight databases"),
    ("data/pipelines-light", "Lightweight Pipelines", "data", 1, "Data pipeline tools (local)"),

    # ai-ml children (depth 1)
    ("ai-ml/llm-orchestration", "LLM Orchestration", "ai-ml", 1, "LLM orchestration frameworks"),
    ("ai-ml/agents", "Agents", "ai-ml", 1, "AI agent frameworks"),
    ("ai-ml/rag", "RAG", "ai-ml", 1, "Retrieval-augmented generation"),
    ("ai-ml/multimodal", "Multimodal", "ai-ml", 1, "Multimodal AI applications"),
    ("ai-ml/embeddings", "Embeddings", "ai-ml", 1, "Embedding models and utilities"),
    ("ai-ml/prompting", "Prompting", "ai-ml", 1, "Prompt management and templating"),
    ("ai-ml/structured-output", "Structured Output", "ai-ml", 1, "JSON extraction and function calling"),
    ("ai-ml/local-inference", "Local Inference", "ai-ml", 1, "Running models locally"),

    # ai-ml/multimodal children (depth 2)
    ("ai-ml/multimodal/vision", "Vision", "ai-ml/multimodal", 2, "Image understanding and OCR"),
    ("ai-ml/multimodal/audio", "Audio", "ai-ml/multimodal", 2, "Speech-to-text, TTS"),
    ("ai-ml/multimodal/video", "Video", "ai-ml/multimodal", 2, "Video understanding"),

    # devtools children (depth 1)
    ("devtools/testing-light", "Lightweight Testing", "devtools", 1, "Testing frameworks"),
    ("devtools/linting", "Linting", "devtools", 1, "Code linting tools"),
    ("devtools/git-tools", "Git Tools", "devtools", 1, "Git utilities"),
    ("devtools/scripting", "Scripting", "devtools", 1, "Task runners and scripting"),

    # utilities children (depth 1)
    ("utilities/file-processing", "File Processing", "utilities", 1, "File handling utilities"),
    ("utilities/text-manipulation", "Text Manipulation", "utilities", 1, "Text processing tools"),
    ("utilities/automation", "Automation", "utilities", 1, "Task automation"),
]

VERTICAL_DOMAINS = [
    # Root domains (depth 0)
    ("finance", "Finance", None, 0, "Financial applications"),
    ("health", "Health", None, 0, "Health and medical applications"),
    ("science", "Science", None, 0, "Scientific tools"),
    ("education", "Education", None, 0, "Educational tools"),
    ("gaming", "Gaming", None, 0, "Game development (indie)"),
    ("media", "Media", None, 0, "Media processing"),
    ("productivity", "Productivity", None, 0, "Productivity tools"),
    ("social", "Social", None, 0, "Social applications"),
    ("general", "General", None, 0, "No specific vertical"),

    # finance children (depth 1)
    ("finance/trading", "Trading", "finance", 1, "Trading and markets"),
    ("finance/crypto", "Crypto", "finance", 1, "Cryptocurrency"),
    ("finance/personal-finance", "Personal Finance", "finance", 1, "Personal finance management"),

    # health children (depth 1)
    ("health/fitness", "Fitness", "health", 1, "Fitness applications"),
    ("health/bioinformatics", "Bioinformatics", "health", 1, "Bioinformatics tools"),
    ("health/medical-apps", "Medical Apps", "health", 1, "Medical applications"),

    # science children (depth 1)
    ("science/physics", "Physics", "science", 1, "Physics simulations and tools"),
    ("science/chemistry", "Chemistry", "science", 1, "Chemistry tools"),
    ("science/research-tools", "Research Tools", "science", 1, "General research utilities"),

    # media children (depth 1)
    ("media/audio", "Audio", "media", 1, "Audio processing"),
    ("media/video", "Video", "media", 1, "Video processing"),
    ("media/image", "Image", "media", 1, "Image processing"),
]


def init_database(reset: bool = False) -> None:
    """Initialize the database with schema and taxonomies."""

    if reset and DB_PATH.exists():
        print(f"Removing existing database: {DB_PATH}")
        DB_PATH.unlink()

    print(f"Initializing database: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    # Read and execute schema
    print("Creating schema...")
    schema_sql = SCHEMA_PATH.read_text()
    conn.executescript(schema_sql)

    # Seed technical domains
    print("Seeding technical domains...")
    conn.executemany(
        """
        INSERT OR IGNORE INTO technical_domains (slug, name, parent_slug, depth, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        TECHNICAL_DOMAINS
    )

    # Seed vertical domains
    print("Seeding vertical domains...")
    conn.executemany(
        """
        INSERT OR IGNORE INTO vertical_domains (slug, name, parent_slug, depth, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        VERTICAL_DOMAINS
    )

    conn.commit()

    # Print summary
    tech_count = conn.execute("SELECT COUNT(*) FROM technical_domains").fetchone()[0]
    vert_count = conn.execute("SELECT COUNT(*) FROM vertical_domains").fetchone()[0]

    print(f"\nDatabase initialized:")
    print(f"  - Technical domains: {tech_count}")
    print(f"  - Vertical domains: {vert_count}")
    print(f"  - Location: {DB_PATH}")

    conn.close()


def print_taxonomy(conn: sqlite3.Connection, table: str, title: str) -> None:
    """Print a taxonomy tree."""
    print(f"\n{title}:")
    print("-" * 40)

    rows = conn.execute(
        f"SELECT slug, name, depth FROM {table} ORDER BY slug"
    ).fetchall()

    for slug, name, depth in rows:
        indent = "  " * depth
        print(f"{indent}{slug}")


def show_taxonomies() -> None:
    """Display current taxonomies."""
    if not DB_PATH.exists():
        print("Database not found. Run init first.")
        return

    conn = sqlite3.connect(DB_PATH)
    print_taxonomy(conn, "technical_domains", "Technical Domains")
    print_taxonomy(conn, "vertical_domains", "Vertical Domains")
    conn.close()


if __name__ == "__main__":
    reset = "--reset" in sys.argv
    show = "--show" in sys.argv

    if show:
        show_taxonomies()
    else:
        init_database(reset=reset)
        show_taxonomies()
