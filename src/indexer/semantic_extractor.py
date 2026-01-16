"""
Semantic extractor - uses LLM to extract capabilities from README + code.

Layer 2 extraction: LLM reads README and directory structure to infer capabilities.

Supports both Anthropic (Claude) and OpenAI APIs.
"""

import json
import os
import urllib.request
import urllib.error
from dataclasses import dataclass
from typing import Optional


@dataclass
class SemanticExtraction:
    """Result of semantic extraction."""
    capabilities: list[str]  # Verb phrases like "renders_tables"
    summary: str  # One-line description
    raw_response: Optional[str] = None


EXTRACTION_PROMPT = """Analyze this GitHub repository and extract its capabilities.

Repository: {repo_name}
Description: {description}

README (excerpt):
{readme}

Directory structure:
{file_tree}

---

Extract:
1. **capabilities**: A list of 3-8 verb phrases describing what this repo enables users to do.
   - Format: verb_object (e.g., "renders_tables", "scrapes_websites", "orchestrates_llm_calls")
   - Be specific, not generic (avoid "helps_users" or "provides_functionality")
   - Focus on the PRIMARY use cases

2. **summary**: A single sentence (max 15 words) describing what this repo does.

Respond in JSON format only:
{{
  "capabilities": ["capability_1", "capability_2", ...],
  "summary": "One sentence summary"
}}
"""


class SemanticExtractor:
    """Extract semantic capabilities using LLM."""

    def __init__(self, provider: str = "anthropic"):
        """
        Initialize extractor.

        Args:
            provider: "anthropic" or "openai"
        """
        self.provider = provider.lower()

        if self.provider == "anthropic":
            self.api_key = os.environ.get("ANTHROPIC_API_KEY")
            if not self.api_key:
                raise ValueError("ANTHROPIC_API_KEY not set in environment")
            self.model = "claude-sonnet-4-20250514"
            self.api_url = "https://api.anthropic.com/v1/messages"
        elif self.provider == "openai":
            self.api_key = os.environ.get("OPENAI_API_KEY")
            if not self.api_key:
                raise ValueError("OPENAI_API_KEY not set in environment")
            self.model = "gpt-4o-mini"
            self.api_url = "https://api.openai.com/v1/chat/completions"
        else:
            raise ValueError(f"Unknown provider: {provider}. Use 'anthropic' or 'openai'")

    def extract(
        self,
        repo_name: str,
        description: str | None,
        readme: str | None,
        file_tree: list[str] | None,
    ) -> SemanticExtraction:
        """
        Extract capabilities from repo content.

        Args:
            repo_name: Full repo name (owner/name)
            description: Repo description from GitHub
            readme: README content (truncated)
            file_tree: List of top-level files

        Returns:
            SemanticExtraction with capabilities and summary
        """
        # Build prompt
        prompt = EXTRACTION_PROMPT.format(
            repo_name=repo_name,
            description=description or "(no description)",
            readme=(readme or "(no README)")[:3000],  # Truncate
            file_tree="\n".join(file_tree[:50]) if file_tree else "(not available)",
        )

        # Call LLM
        try:
            response_text = self._call_llm(prompt)
        except Exception as e:
            print(f"LLM call failed: {e}")
            return SemanticExtraction(
                capabilities=[],
                summary=description or "",
                raw_response=str(e),
            )

        # Parse JSON response
        try:
            # Extract JSON from response (handle markdown code blocks)
            json_str = response_text
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0]
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]

            data = json.loads(json_str.strip())

            return SemanticExtraction(
                capabilities=data.get("capabilities", []),
                summary=data.get("summary", ""),
                raw_response=response_text,
            )
        except json.JSONDecodeError as e:
            print(f"Failed to parse LLM response: {e}")
            return SemanticExtraction(
                capabilities=[],
                summary=description or "",
                raw_response=response_text,
            )

    def _call_llm(self, prompt: str) -> str:
        """Call the LLM API."""
        if self.provider == "anthropic":
            return self._call_anthropic(prompt)
        else:
            return self._call_openai(prompt)

    def _call_anthropic(self, prompt: str) -> str:
        """Call Anthropic Claude API."""
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }

        data = {
            "model": self.model,
            "max_tokens": 1024,
            "messages": [
                {"role": "user", "content": prompt}
            ],
        }

        req = urllib.request.Request(
            self.api_url,
            data=json.dumps(data).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode())
            return result["content"][0]["text"]

    def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API."""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 1024,
        }

        req = urllib.request.Request(
            self.api_url,
            data=json.dumps(data).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode())
            return result["choices"][0]["message"]["content"]


# Quick test
if __name__ == "__main__":
    # Load .env if present
    from pathlib import Path
    env_file = Path(__file__).parent.parent.parent / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                os.environ[key.strip()] = value.strip()

    # Test with sample data
    provider = "anthropic" if os.environ.get("ANTHROPIC_API_KEY") else "openai"
    print(f"Using provider: {provider}")

    extractor = SemanticExtractor(provider=provider)

    result = extractor.extract(
        repo_name="Textualize/rich",
        description="Rich text and beautiful formatting in the terminal",
        readme="""# Rich

Rich is a Python library for _rich_ text and beautiful formatting in the terminal.

The Rich API makes it easy to add color and style to terminal output. Rich can also render pretty tables, progress bars, markdown, syntax highlighted source code, tracebacks, and more — out of the box.

## Features

- Syntax highlighting
- Tables
- Progress bars
- Markdown rendering
- Pretty tracebacks
""",
        file_tree=["rich/", "tests/", "README.md", "pyproject.toml"],
    )

    print(f"\nCapabilities: {result.capabilities}")
    print(f"Summary: {result.summary}")
