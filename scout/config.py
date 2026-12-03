from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

import yaml

DEFAULT_CONFIG_PATH = Path(__file__).parent.parent / "config" / "scout.yaml"

DEFAULTS = {
    "model": "claude-sonnet-4-6",
    "max_ideas": 8,
    "arxiv_categories": ["cs.AI", "cs.LG", "cs.CL"],
    "keywords": [],
    "watched_repos": [],
    "trending_topics": ["ai-agents", "llm"],
    "lookback_days": 7,
    "issue_lookback_days": 14,
}


@dataclass
class ScoutConfig:
    model: str
    max_ideas: int
    arxiv_categories: List[str]
    keywords: List[str]
    watched_repos: List[str]
    trending_topics: List[str]
    lookback_days: int
    issue_lookback_days: int


def load_config(path: str | Path | None = None) -> ScoutConfig:
    cfg_path = Path(path) if path else DEFAULT_CONFIG_PATH
    raw: dict = {}
    if cfg_path.exists():
        with open(cfg_path) as f:
            raw = yaml.safe_load(f) or {}
    merged = {**DEFAULTS, **raw}
    return ScoutConfig(
        model=merged["model"],
        max_ideas=int(merged["max_ideas"]),
        arxiv_categories=list(merged["arxiv_categories"]),
        keywords=list(merged["keywords"]),
        watched_repos=list(merged["watched_repos"]),
        trending_topics=list(merged["trending_topics"]),
        lookback_days=int(merged["lookback_days"]),
        issue_lookback_days=int(merged["issue_lookback_days"]),
    )
