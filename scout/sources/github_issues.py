from __future__ import annotations

import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

import httpx

logger = logging.getLogger(__name__)

GH_API = "https://api.github.com"
ISSUE_LABELS = ["good first issue", "help wanted"]


def _headers() -> Dict[str, str]:
    token = os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
    h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def fetch(watched_repos: List[str], lookback_days: int) -> List[Dict[str, Any]]:
    cutoff = (datetime.now(tz=timezone.utc) - timedelta(days=lookback_days)).isoformat()
    items: List[Dict[str, Any]] = []
    for repo in watched_repos:
        for label in ISSUE_LABELS:
            try:
                issues = _fetch_repo_issues(repo, label, cutoff)
                items.extend(issues)
            except Exception as exc:
                logger.warning("GitHub issues fetch failed for %s / %s: %s", repo, label, exc)
    seen_ids: set = set()
    deduped = []
    for item in items:
        if item["id"] not in seen_ids:
            seen_ids.add(item["id"])
            deduped.append(item)
    return deduped


def _fetch_repo_issues(repo: str, label: str, since: str) -> List[Dict[str, Any]]:
    url = f"{GH_API}/repos/{repo}/issues"
    params = {"labels": label, "state": "open", "since": since, "per_page": 30}
    resp = httpx.get(url, params=params, headers=_headers(), timeout=20, follow_redirects=True)
    resp.raise_for_status()
    items = []
    for issue in resp.json():
        if "pull_request" in issue:
            continue
        items.append(
            {
                "id": f"ghissue:{issue['number']}@{repo}",
                "title": issue.get("title", ""),
                "abstract": (issue.get("body") or "")[:500],
                "url": issue.get("html_url", ""),
                "repo": repo,
                "source": "github_issue",
            }
        )
    return items
