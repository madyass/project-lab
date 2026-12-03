from __future__ import annotations

import argparse
import logging
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

from scout.config import ScoutConfig, load_config
from scout.output.digest_writer import write_digest
from scout.output.issue_creator import create_digest_issue
from scout.processing.dedup import STATE_PATH, filter_new, load_seen, save_seen
from scout.processing.scoring import rank_items, ranked_to_ideas
from scout.sources import arxiv, github_issues, github_trending, huggingface

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)

REPO = os.getenv("REPO", "madyass/project-lab")


def fetch_all(config: ScoutConfig) -> List[Dict[str, Any]]:
    tasks: List[Tuple[str, Callable]] = [
        ("arXiv", lambda: arxiv.fetch(config.arxiv_categories, config.keywords, config.lookback_days)),
        ("HuggingFace", lambda: huggingface.fetch(config.lookback_days)),
        ("GitHub issues", lambda: github_issues.fetch(config.watched_repos, config.issue_lookback_days)),
        ("GitHub trending", lambda: github_trending.fetch(config.trending_topics, config.lookback_days)),
    ]
    items: List[Dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        future_to_name = {pool.submit(fn): name for name, fn in tasks}
        for future in as_completed(future_to_name):
            name = future_to_name[future]
            try:
                result = future.result()
                logger.info("%s returned %d items", name, len(result))
                items.extend(result)
            except Exception as exc:
                logger.warning("%s fetch raised an exception: %s", name, exc)
    return items


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Weekly project idea scout")
    parser.add_argument("--dry-run", action="store_true", help="Print digest; do not create issues or update state")
    parser.add_argument("--config", default=None, help="Path to scout.yaml (default: config/scout.yaml)")
    parser.add_argument("--since", default=None, help="Override lookback date (YYYY-MM-DD)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)

    if args.dry_run:
        logger.info("Running in dry-run mode — no issues will be created")

    items = fetch_all(config)
    logger.info("Fetched %d total items across all sources", len(items))

    seen = load_seen(STATE_PATH)
    new_items = filter_new(items, seen)
    logger.info("%d new items after deduplication", len(new_items))

    if not new_items:
        logger.info("Nothing new this week. Exiting.")
        sys.exit(0)

    if os.getenv("ANTHROPIC_API_KEY"):
        from scout.processing.claude_client import generate_ideas
        ideas = generate_ideas(new_items, config)
        if not ideas:
            logger.warning("Claude returned no ideas; falling back to keyword scoring")
            ideas = ranked_to_ideas(rank_items(new_items, config.keywords)[: config.max_ideas])
    else:
        logger.info("No ANTHROPIC_API_KEY; using keyword scoring fallback")
        ideas = ranked_to_ideas(rank_items(new_items, config.keywords)[: config.max_ideas])

    logger.info("Produced %d ideas", len(ideas))
    date_str = date.today().isoformat()
    digest = write_digest(ideas, date_str, dry_run=args.dry_run)

    if args.dry_run:
        print(digest)
    else:
        create_digest_issue(REPO, date_str, digest)
        save_seen(new_items, seen, STATE_PATH)
        logger.info("Done. State updated and issue created.")


if __name__ == "__main__":
    main()
