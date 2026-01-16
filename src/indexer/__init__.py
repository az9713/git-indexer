"""
Capability Index - Indexer Module

Components:
- GitHubClient: Fetch repo metadata from GitHub API
- DomainExtractor: Map repos to taxonomy domains (Layer 1)
- SemanticExtractor: Extract capabilities via LLM (Layer 2)
- RepoIndexer: Orchestrate the indexing pipeline
"""

from indexer.github_client import GitHubClient, RepoData
from indexer.domain_extractor import DomainExtractor, DomainMatch
from indexer.semantic_extractor import SemanticExtractor, SemanticExtraction
from indexer.indexer import RepoIndexer

__all__ = [
    "GitHubClient",
    "RepoData",
    "DomainExtractor",
    "DomainMatch",
    "SemanticExtractor",
    "SemanticExtraction",
    "RepoIndexer",
]
