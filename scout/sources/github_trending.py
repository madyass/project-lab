from __future__ import annotations

import logging
import os
from datetime import date, timedelta
from typing import Any, Dict, List

import httpx

logger = logging.getLogger(__name__)

GH_SEARCH_API = "https://api.github.com/search/repositories"


def _headers() -> Dict[str, str]:
    token = os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
    h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def fetch(topics: List[str], lookback_days: int) -> List[Dict[str, Any]]:
    since = (date.today() - timedelta(days=lookback_days * 4)).isoformat()
    items: List[Dict[str, Any]] = []
    seen_ids: set = set()
    for topic in topics:
        try:
            repos = _search_topic(topic, since)
            for r in repos:
                if r["id"] not in seen_ids:
                    seen_ids.add(r["id"])
                    items.append(r)
        except Exception as exc:
            logger.warning("GitHub trending fetch failed for topic %s: %s", topic, exc)
    return items


def _search_topic(topic: str, since: str) -> List[Dict[str, Any]]:
    query = f"topic:{topic} created:>{since} stars:>10"
    params = {"q": query, "sort": "stars", "order": "desc", "per_page": 15}
    resp = httpx.get(GH_SEARCH_API, params=params, headers=_headers(), timeout=20)
    resp.raise_for_status()
    items = []
    for repo in resp.json().get("items", []):
        items.append(
            {
                "id": f"ghrepo:{repo['full_name']}",
                "title": repo.get("name", ""),
                "abstract": repo.get("description") or "",
                "url": repo.get("html_url", ""),
                "stars": repo.get("stargazers_count", 0),
                "source": "github_trending",
            }
        )
    return items
