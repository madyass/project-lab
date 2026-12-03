from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

import httpx

logger = logging.getLogger(__name__)

HF_API = "https://huggingface.co/api/daily_papers"


def fetch(lookback_days: int) -> List[Dict[str, Any]]:
    cutoff = datetime.now(tz=timezone.utc) - timedelta(days=lookback_days)
    try:
        resp = httpx.get(HF_API, params={"limit": 50}, timeout=30)
        resp.raise_for_status()
        return _parse(resp.json(), cutoff)
    except Exception as exc:
        logger.warning("HuggingFace fetch failed: %s", exc)
        return []


def _parse(data: list, cutoff: datetime) -> List[Dict[str, Any]]:
    items = []
    for paper in data:
        try:
            published_at_str = paper.get("publishedAt") or paper.get("createdAt", "")
            if published_at_str:
                published_at = datetime.fromisoformat(published_at_str.replace("Z", "+00:00"))
                if published_at < cutoff:
                    continue
            paper_info = paper.get("paper", paper)
            paper_id = paper_info.get("id", "")
            title = paper_info.get("title", "")
            abstract = paper_info.get("summary", paper_info.get("abstract", ""))
            if not paper_id or not title:
                continue
            items.append(
                {
                    "id": f"hf:{paper_id}",
                    "title": title.strip(),
                    "abstract": abstract.strip(),
                    "url": f"https://huggingface.co/papers/{paper_id}",
                    "source": "huggingface",
                }
            )
        except Exception as exc:
            logger.debug("Skipping HF paper: %s", exc)
    return items
