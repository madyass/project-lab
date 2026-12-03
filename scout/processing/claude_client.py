from __future__ import annotations

import json
import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a research assistant for an AI/ML grad student (AI & Data Engineering undergrad, graduating 2027).
Core interests: LLM agents & multi-agent systems, AI agent security / prompt injection, robotics & VLA models,
deep generative models, algorithms & optimization.

Your job: given a list of recent papers and repos, produce 5-8 concrete solo-implementable project ideas.

Prefer:
- Papers without public code (opportunity to implement from scratch)
- Projects a single person can complete in days to weeks
- Ideas that build portfolio value for grad school applications

For each idea return a JSON object with these exact keys:
  title        (str)  — short descriptive name
  type         (str)  — one of: sprint, medium, long, oss
  estimated_time (str) — e.g. "2 days", "1 week", "3 weeks"
  why          (str)  — 2-3 sentences: why interesting, what you'll learn
  plan         (list of 3 str) — concrete implementation steps
  links        (list of str)  — relevant URLs (paper, repo, dataset)

Respond with ONLY a JSON array. No prose, no markdown fences.\
"""


def generate_ideas(items: List[Dict[str, Any]], config: Any) -> List[Dict[str, Any]]:
    try:
        import anthropic
    except ImportError:
        logger.warning("anthropic SDK not installed; skipping Claude processing")
        return []

    shortlist = items[: min(30, len(items))]
    item_lines = []
    for i, item in enumerate(shortlist, 1):
        item_lines.append(
            f"{i}. [{item['source']}] {item['title']}\n"
            f"   URL: {item.get('url', '')}\n"
            f"   Abstract: {item.get('abstract', '')[:300]}"
        )
    user_content = "Here are recent papers and repos:\n\n" + "\n\n".join(item_lines)
    user_content += f"\n\nProduce {config.max_ideas} project ideas as a JSON array."

    client = anthropic.Anthropic()
    try:
        message = client.messages.create(
            model=config.model,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_content}],
        )
        raw = message.content[0].text.strip()
        ideas = json.loads(raw)
        if not isinstance(ideas, list):
            raise ValueError("Expected a JSON array")
        return ideas[: config.max_ideas]
    except Exception as exc:
        logger.warning("Claude API call failed: %s", exc)
        return []
