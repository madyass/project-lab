#!/usr/bin/env bash
# Creates a GitHub Projects v2 board for project-lab.
# Usage: bash scripts/setup_project_board.sh [owner]
# Default owner is madyass.

set -euo pipefail

OWNER="${1:-madyass}"
TITLE="Project Lab"

echo "Creating GitHub Projects v2 board for @$OWNER ..."

PROJECT_URL=$(gh project create \
  --owner "$OWNER" \
  --title "$TITLE" \
  --format json 2>/dev/null | python3 -c "import sys,json; print(json.load(sys.stdin)['url'])" 2>/dev/null || true)

if [ -z "$PROJECT_URL" ]; then
  echo ""
  echo "⚠️  Automatic board creation failed (this is common with Projects v2 GraphQL)."
  echo "Create the board manually in 2 minutes:"
  echo ""
  echo "  1. Go to https://github.com/users/$OWNER/projects/new"
  echo "  2. Title: \"$TITLE\", visibility: Public, template: Board"
  echo "  3. Rename the default columns to:"
  echo "       Backlog | Selected | In progress | Done | Dropped"
  echo "  4. Add a 'Status' single-select field with the same 5 options if not auto-created."
  echo "  5. Link the board to the madyass/project-lab repo:"
  echo "       Board settings → Linked repositories → Add repository"
  echo ""
  exit 0
fi

echo "Board created: $PROJECT_URL"
echo ""
echo "Next: add a 'Status' field and link the board to madyass/project-lab."
echo "  gh project field-create <NUMBER> --owner $OWNER --name Status \\"
echo "    --data-type SINGLE_SELECT"
echo ""
echo "Then link the repo via the board UI:"
echo "  $PROJECT_URL → Settings → Linked repositories"
