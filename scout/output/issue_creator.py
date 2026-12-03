from __future__ import annotations

import logging
import subprocess
import sys

logger = logging.getLogger(__name__)


def create_digest_issue(repo: str, date_str: str, body: str, dry_run: bool = False) -> None:
    title = f"Scout digest – {date_str}"
    if dry_run:
        print(f"[dry-run] Would create issue: {title!r} in {repo}")
        return
    cmd = [
        "gh", "issue", "create",
        "--repo", repo,
        "--title", title,
        "--body", body,
        "--label", "source:scout",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        logger.error("gh issue create failed:\n%s", result.stderr)
        sys.exit(1)
    logger.info("Created issue: %s", result.stdout.strip())
