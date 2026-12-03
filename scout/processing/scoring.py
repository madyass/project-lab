from __future__ import annotations

import re
from typing import Any, Dict, List

_MEDIUM_HINTS = re.compile(
    r"\b(benchmark|dataset|survey|framework|system|platform|large.scale|extensive|comprehensive)\b", re.I
)
_LONG_HINTS = re.compile(r"\b(months|year|ongoing|longitudinal|infrastructure)\b", re.I)

_SOURCE_PLANS: Dict[str, List[str]] = {
    "arxiv": [
        "Read the paper; reproduce the core experiment on a small dataset",
        "Implement the key method from scratch (no existing code)",
        "Compare to the reported baseline and write a one-page summary",
    ],
    "huggingface": [
        "Read the paper and identify the simplest reproducible experiment",
        "Implement or fine-tune using the released model/dataset",
        "Document results and differences from the paper",
    ],
    "github_issue": [
        "Read the issue thread and understand the codebase context",
        "Implement the fix or feature locally with tests",
        "Open a pull request and respond to review feedback",
    ],
    "github_trending": [
        "Clone the repo and run the demo end-to-end",
        "Identify an improvement or missing feature and implement it",
        "Open a PR or write a short evaluation report",
    ],
}

_DEFAULT_PLAN = [
    "Understand the problem and gather related work",
    "Implement a minimal working version",
    "Evaluate and document results",
]


def score_item(item: Dict[str, Any], keywords: List[str]) -> int:
    text = (item.get("title", "") + " " + item.get("abstract", "")).lower()
    return sum(1 for kw in keywords if kw.lower() in text)


def rank_items(items: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
    scored = [(score_item(item, keywords), item) for item in items]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item for _, item in scored]


def _infer_type(item: Dict[str, Any]) -> str:
    source = item.get("source", "")
    if source == "github_issue":
        return "oss"
    text = item.get("title", "") + " " + item.get("abstract", "")
    if _LONG_HINTS.search(text):
        return "long"
    if _MEDIUM_HINTS.search(text):
        return "medium"
    return "sprint"


def _estimated_time(idea_type: str) -> str:
    return {"sprint": "2–3 days", "medium": "2–3 weeks", "long": "1–2 months", "oss": "1–2 weeks"}[idea_type]


def _extract_why(item: Dict[str, Any]) -> str:
    abstract = (item.get("abstract") or "").strip()
    if not abstract:
        return f"Trending {item.get('source', 'item')} worth exploring."
    sentences = re.split(r"(?<=[.!?])\s+", abstract)
    return " ".join(sentences[:2])


def ranked_to_ideas(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    ideas = []
    for item in items:
        source = item.get("source", "unknown")
        idea_type = _infer_type(item)
        ideas.append(
            {
                "title": item.get("title", ""),
                "type": idea_type,
                "estimated_time": _estimated_time(idea_type),
                "why": _extract_why(item),
                "plan": _SOURCE_PLANS.get(source, _DEFAULT_PLAN),
                "links": [item.get("url", "")],
            }
        )
    return ideas
