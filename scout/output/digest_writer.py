from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

DIGESTS_DIR = Path(__file__).parent.parent.parent / "digests"

TYPE_BADGE = {
    "sprint": "🟦 sprint",
    "medium": "🟨 medium",
    "long": "🟥 long",
    "oss": "🟩 oss",
}


def render_digest(ideas: List[Dict[str, Any]], date_str: str) -> str:
    lines = [f"# Scout digest — {date_str}", ""]
    if not ideas:
        lines.append("_No new ideas found this week._")
        return "\n".join(lines)

    for idea in ideas:
        badge = TYPE_BADGE.get(idea.get("type", "sprint"), "🔷")
        time_est = idea.get("estimated_time", "?")
        title = idea.get("title", "Untitled")
        why = idea.get("why", "")
        plan = idea.get("plan", [])
        links = idea.get("links", [])

        lines.append(f"- [ ] **{title}**")
        lines.append(f"  {badge} · est. {time_est}")
        if why:
            lines.append(f"  > {why}")
        if plan:
            lines.append("  **Plan:**")
            for i, step in enumerate(plan[:3], 1):
                lines.append(f"  {i}. {step}")
        if links:
            lines.append("  **Links:** " + " · ".join(f"[link]({url})" for url in links if url))
        lines.append("")

    return "\n".join(lines)


def write_digest(ideas: List[Dict[str, Any]], date_str: str, dry_run: bool = False) -> str:
    content = render_digest(ideas, date_str)
    if not dry_run:
        DIGESTS_DIR.mkdir(parents=True, exist_ok=True)
        (DIGESTS_DIR / f"{date_str}.md").write_text(content, encoding="utf-8")
    return content
