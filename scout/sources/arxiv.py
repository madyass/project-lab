from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from typing import Any, Dict, List
from urllib.parse import urlencode

import httpx

logger = logging.getLogger(__name__)

ARXIV_API = "https://export.arxiv.org/api/query"
NS = {"atom": "http://www.w3.org/2005/Atom"}


def fetch(categories: List[str], keywords: List[str], lookback_days: int) -> List[Dict[str, Any]]:
    since = (date.today() - timedelta(days=lookback_days)).strftime("%Y%m%d")
    cat_query = " OR ".join(f"cat:{c}" for c in categories)
    kw_query = " OR ".join(f'ti:"{k}" OR abs:"{k}"' for k in keywords[:10])
    search_query = f"({cat_query}) AND submittedDate:[{since}0000 TO *]"
    if kw_query:
        search_query = f"({cat_query} AND ({kw_query})) AND submittedDate:[{since}0000 TO *]"

    params = urlencode({"search_query": search_query, "start": 0, "max_results": 100, "sortBy": "submittedDate", "sortOrder": "descending"})
    url = f"{ARXIV_API}?{params}"
    try:
        resp = httpx.get(url, timeout=30, follow_redirects=True)
        resp.raise_for_status()
        return _parse_feed(resp.text)
    except Exception as exc:
        logger.warning("arXiv fetch failed: %s", exc)
        return []


def _parse_feed(xml_text: str) -> List[Dict[str, Any]]:
    root = ET.fromstring(xml_text)
    items = []
    for entry in root.findall("atom:entry", NS):
        arxiv_id_el = entry.find("atom:id", NS)
        title_el = entry.find("atom:title", NS)
        summary_el = entry.find("atom:summary", NS)
        if arxiv_id_el is None or title_el is None:
            continue
        raw_id = arxiv_id_el.text or ""
        arxiv_id = raw_id.split("/abs/")[-1].strip()
        items.append(
            {
                "id": f"arxiv:{arxiv_id}",
                "title": (title_el.text or "").strip().replace("\n", " "),
                "abstract": (summary_el.text or "").strip().replace("\n", " ") if summary_el is not None else "",
                "url": f"https://arxiv.org/abs/{arxiv_id}",
                "source": "arxiv",
            }
        )
    return items
