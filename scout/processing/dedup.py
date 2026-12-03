from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Set

STATE_PATH = Path(__file__).parent.parent / "state" / "seen.json"


def load_seen(path: Path | None = None) -> Set[str]:
    p = Path(path) if path else STATE_PATH
    if not p.exists():
        return set()
    with open(p) as f:
        data = json.load(f)
    return set(data.get("ids", []))


def filter_new(items: List[Dict[str, Any]], seen: Set[str]) -> List[Dict[str, Any]]:
    return [item for item in items if item["id"] not in seen]


def save_seen(new_items: List[Dict[str, Any]], seen: Set[str], path: Path | None = None) -> None:
    p = Path(path) if path else STATE_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    merged = seen | {item["id"] for item in new_items}
    with open(p, "w") as f:
        json.dump({"ids": sorted(merged)}, f, indent=2)
