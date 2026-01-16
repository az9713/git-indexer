"""
Domain extractor - maps repo metadata to taxonomy domains.

Layer 1 extraction: Uses topics, language, and known library mappings.
"""

from dataclasses import dataclass


@dataclass
class DomainMatch:
    """A matched domain with confidence."""
    slug: str
    confidence: float
    source: str  # 'topic', 'dependency', 'language', 'keyword'


# Known library/topic to domain mappings
TOPIC_TO_TECHNICAL = {
    # cli-terminal
    "cli": "cli-terminal",
    "terminal": "cli-terminal",
    "command-line": "cli-terminal",
    "tui": "cli-terminal/tui-frameworks",
    "terminal-ui": "cli-terminal/tui-frameworks",
    "argparse": "cli-terminal/argument-parsing",

    # web
    "web": "web",
    "http": "web/http-clients",
    "http-client": "web/http-clients",
    "web-scraping": "web/scraping",
    "scraping": "web/scraping",
    "crawler": "web/scraping",
    "web-framework": "web/frameworks-light",
    "fastapi": "web/frameworks-light",
    "flask": "web/frameworks-light",
    "express": "web/frameworks-light",
    "browser-automation": "web/browser-automation",
    "selenium": "web/browser-automation",
    "playwright": "web/browser-automation",
    "puppeteer": "web/browser-automation",
    "static-site": "web/static-sites",
    "static-site-generator": "web/static-sites",

    # data
    "data": "data",
    "data-science": "data",
    "pandas": "data/transformation",
    "dataframe": "data/transformation",
    "data-transformation": "data/transformation",
    "data-visualization": "data/visualization",
    "visualization": "data/visualization",
    "plotting": "data/visualization",
    "database": "data/databases-light",
    "sqlite": "data/databases-light",
    "duckdb": "data/databases-light",
    "data-pipeline": "data/pipelines-light",
    "etl": "data/pipelines-light",

    # ai-ml
    "ai": "ai-ml",
    "machine-learning": "ai-ml",
    "llm": "ai-ml/llm-orchestration",
    "langchain": "ai-ml/llm-orchestration",
    "llamaindex": "ai-ml/llm-orchestration",
    "agent": "ai-ml/agents",
    "agents": "ai-ml/agents",
    "ai-agent": "ai-ml/agents",
    "autonomous-agent": "ai-ml/agents",
    "rag": "ai-ml/rag",
    "retrieval-augmented-generation": "ai-ml/rag",
    "multimodal": "ai-ml/multimodal",
    "computer-vision": "ai-ml/multimodal/vision",
    "ocr": "ai-ml/multimodal/vision",
    "image-recognition": "ai-ml/multimodal/vision",
    "speech-to-text": "ai-ml/multimodal/audio",
    "text-to-speech": "ai-ml/multimodal/audio",
    "tts": "ai-ml/multimodal/audio",
    "stt": "ai-ml/multimodal/audio",
    "video-processing": "ai-ml/multimodal/video",
    "embeddings": "ai-ml/embeddings",
    "vector-embeddings": "ai-ml/embeddings",
    "prompt": "ai-ml/prompting",
    "prompt-engineering": "ai-ml/prompting",
    "json-extraction": "ai-ml/structured-output",
    "function-calling": "ai-ml/structured-output",
    "ollama": "ai-ml/local-inference",
    "llama-cpp": "ai-ml/local-inference",
    "local-llm": "ai-ml/local-inference",

    # devtools
    "testing": "devtools/testing-light",
    "pytest": "devtools/testing-light",
    "jest": "devtools/testing-light",
    "linter": "devtools/linting",
    "linting": "devtools/linting",
    "code-quality": "devtools/linting",
    "git": "devtools/git-tools",
    "github": "devtools/git-tools",
    "task-runner": "devtools/scripting",
    "build-tool": "devtools/scripting",
    "makefile": "devtools/scripting",

    # deployment
    "deployment": "deployment-simple",
    "docker": "deployment-simple",
    "serverless": "deployment-simple",

    # utilities
    "file-processing": "utilities/file-processing",
    "file-system": "utilities/file-processing",
    "text-processing": "utilities/text-manipulation",
    "regex": "utilities/text-manipulation",
    "parser": "utilities/text-manipulation",
    "automation": "utilities/automation",
    "cron": "utilities/automation",
    "scheduler": "utilities/automation",
}

TOPIC_TO_VERTICAL = {
    # finance
    "finance": "finance",
    "fintech": "finance",
    "trading": "finance/trading",
    "stock": "finance/trading",
    "stocks": "finance/trading",
    "quantitative-finance": "finance/trading",
    "cryptocurrency": "finance/crypto",
    "crypto": "finance/crypto",
    "bitcoin": "finance/crypto",
    "ethereum": "finance/crypto",
    "blockchain": "finance/crypto",
    "personal-finance": "finance/personal-finance",
    "budgeting": "finance/personal-finance",

    # health
    "health": "health",
    "healthcare": "health",
    "fitness": "health/fitness",
    "workout": "health/fitness",
    "bioinformatics": "health/bioinformatics",
    "genomics": "health/bioinformatics",
    "medical": "health/medical-apps",

    # science
    "science": "science",
    "scientific": "science",
    "physics": "science/physics",
    "simulation": "science/physics",
    "chemistry": "science/chemistry",
    "research": "science/research-tools",
    "academic": "science/research-tools",

    # education
    "education": "education",
    "learning": "education",
    "tutorial": "education",

    # gaming
    "game": "gaming",
    "gamedev": "gaming",
    "game-development": "gaming",

    # media
    "media": "media",
    "audio": "media/audio",
    "music": "media/audio",
    "video": "media/video",
    "video-editing": "media/video",
    "image": "media/image",
    "image-processing": "media/image",

    # productivity
    "productivity": "productivity",
    "todo": "productivity",
    "notes": "productivity",
    "note-taking": "productivity",

    # social
    "social": "social",
    "social-media": "social",
    "chat": "social",
}

# Known repo names to domains (for popular repos)
KNOWN_REPOS = {
    # cli-terminal
    "pallets/click": [("cli-terminal/argument-parsing", 1.0)],
    "tiangolo/typer": [("cli-terminal/argument-parsing", 1.0)],
    "Textualize/rich": [("cli-terminal/output-formatting", 1.0)],
    "Textualize/textual": [("cli-terminal/tui-frameworks", 1.0)],
    "charmbracelet/bubbletea": [("cli-terminal/tui-frameworks", 1.0)],

    # web
    "psf/requests": [("web/http-clients", 1.0)],
    "encode/httpx": [("web/http-clients", 1.0)],
    "beautifulsoup4": [("web/scraping", 1.0)],
    "scrapy/scrapy": [("web/scraping", 1.0)],
    "tiangolo/fastapi": [("web/frameworks-light", 1.0)],
    "pallets/flask": [("web/frameworks-light", 1.0)],
    "microsoft/playwright": [("web/browser-automation", 1.0)],
    "puppeteer/puppeteer": [("web/browser-automation", 1.0)],

    # data
    "pandas-dev/pandas": [("data/transformation", 1.0)],
    "pola-rs/polars": [("data/transformation", 1.0)],
    "plotly/plotly.py": [("data/visualization", 1.0)],
    "matplotlib/matplotlib": [("data/visualization", 1.0)],
    "duckdb/duckdb": [("data/databases-light", 1.0)],

    # ai-ml
    "langchain-ai/langchain": [("ai-ml/llm-orchestration", 1.0)],
    "run-llama/llama_index": [("ai-ml/llm-orchestration", 1.0)],
    "microsoft/autogen": [("ai-ml/agents", 1.0)],
    "joaomdmoura/crewAI": [("ai-ml/agents", 1.0)],
    "browser-use/browser-use": [("ai-ml/agents", 1.0), ("web/browser-automation", 0.8)],
    "ollama/ollama": [("ai-ml/local-inference", 1.0)],
    "ggerganov/llama.cpp": [("ai-ml/local-inference", 1.0)],
    "openai/whisper": [("ai-ml/multimodal/audio", 1.0)],

    # devtools
    "pytest-dev/pytest": [("devtools/testing-light", 1.0)],
    "astral-sh/ruff": [("devtools/linting", 1.0)],
    "eslint/eslint": [("devtools/linting", 1.0)],
}


class DomainExtractor:
    """Extract domain tags from repo metadata."""

    def __init__(self):
        self.topic_to_technical = TOPIC_TO_TECHNICAL
        self.topic_to_vertical = TOPIC_TO_VERTICAL
        self.known_repos = KNOWN_REPOS

    def extract(
        self,
        full_name: str,
        topics: list[str],
        description: str | None = None,
        language: str | None = None,
    ) -> tuple[list[DomainMatch], list[DomainMatch]]:
        """
        Extract technical and vertical domains from repo metadata.

        Returns:
            (technical_matches, vertical_matches)
        """
        technical = []
        vertical = []

        # Check known repos first
        if full_name in self.known_repos:
            for slug, conf in self.known_repos[full_name]:
                technical.append(DomainMatch(slug, conf, "known_repo"))

        # Process topics
        for topic in topics:
            topic_lower = topic.lower()

            if topic_lower in self.topic_to_technical:
                slug = self.topic_to_technical[topic_lower]
                technical.append(DomainMatch(slug, 0.9, "topic"))

            if topic_lower in self.topic_to_vertical:
                slug = self.topic_to_vertical[topic_lower]
                vertical.append(DomainMatch(slug, 0.9, "topic"))

        # Process description keywords
        if description:
            desc_lower = description.lower()
            for keyword, slug in self.topic_to_technical.items():
                if keyword in desc_lower and len(keyword) > 3:  # Avoid short matches
                    technical.append(DomainMatch(slug, 0.6, "keyword"))
                    break  # Only add one from description

            for keyword, slug in self.topic_to_vertical.items():
                if keyword in desc_lower and len(keyword) > 3:
                    vertical.append(DomainMatch(slug, 0.6, "keyword"))
                    break

        # Deduplicate, keeping highest confidence
        technical = self._dedupe(technical)
        vertical = self._dedupe(vertical)

        # Default to 'general' vertical if none found
        if not vertical:
            vertical.append(DomainMatch("general", 0.5, "default"))

        return technical, vertical

    def _dedupe(self, matches: list[DomainMatch]) -> list[DomainMatch]:
        """Deduplicate matches, keeping highest confidence for each slug."""
        by_slug: dict[str, DomainMatch] = {}
        for m in matches:
            if m.slug not in by_slug or m.confidence > by_slug[m.slug].confidence:
                by_slug[m.slug] = m
        return list(by_slug.values())


# Quick test
if __name__ == "__main__":
    extractor = DomainExtractor()

    # Test with sample data
    test_cases = [
        ("Textualize/rich", ["python", "terminal", "cli"], "Rich text and beautiful formatting in the terminal"),
        ("langchain-ai/langchain", ["llm", "ai", "agents"], "Building applications with LLMs"),
        ("some/fintech-app", ["python", "trading", "stocks"], "Algorithmic trading platform"),
        ("random/project", ["python"], "A random project"),
    ]

    for full_name, topics, desc in test_cases:
        tech, vert = extractor.extract(full_name, topics, desc)
        print(f"\n{full_name}:")
        print(f"  Topics: {topics}")
        print(f"  Technical: {[(m.slug, m.confidence) for m in tech]}")
        print(f"  Vertical: {[(m.slug, m.confidence) for m in vert]}")
