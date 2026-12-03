#!/usr/bin/env bash
# Creates all project-lab labels idempotently.
# Usage: bash scripts/setup_labels.sh [owner/repo]
# Default repo is madyass/project-lab.

set -euo pipefail

REPO="${1:-madyass/project-lab}"

echo "Setting up labels in $REPO ..."

create_label() {
  local name="$1" color="$2" description="$3"
  gh label create "$name" \
    --repo "$REPO" \
    --color "$color" \
    --description "$description" \
    --force
  echo "  ✓ $name"
}

# Type labels
create_label "type:sprint"  "0075ca" "Short project (1–3 days)"
create_label "type:medium"  "e4e669" "Medium project (2–4 weeks)"
create_label "type:long"    "d93f0b" "Long-running flagship (months)"
create_label "type:oss"     "0e8a16" "Contribution to another repo"

# Source labels
create_label "source:scout" "bfd4f2" "Found by the weekly scout"
create_label "source:me"    "d4c5f9" "My own idea"

# Status labels
create_label "status:selected"    "f9d0c4" "Chosen for the next sprint"
create_label "status:in-progress" "fef2c0" "Currently being worked on"
create_label "status:done"        "c2e0c6" "Completed"
create_label "status:dropped"     "eeeeee" "Abandoned (see comment for reason)"

echo ""
echo "Done. All labels created/updated in $REPO."
