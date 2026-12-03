# CLAUDE.md — project-lab workflow

This file is the authoritative guide for Claude Code sessions in this repository. Read it before taking any action.

---

## Overview

`project-lab` is a personal research lab for [@madyass](https://github.com/madyass): an AI & Data Engineering undergrad (ITU, graduating 2027) focused on LLM agents, AI security, robotics/VLA, generative models, and algorithms. This repo acts as a portfolio for grad school applications.

**Key interests:** LLM agents & multi-agent systems · AI agent security / prompt injection · Robotics & VLA models · Deep generative models · Algorithms & optimization

---

## Repository layout

```
project-lab/
├── README.md                  # Overview + auto-maintained project table
├── CLAUDE.md                  # This file
├── config/scout.yaml          # Scout configuration (keywords, model, sources)
├── templates/
│   ├── project-spec.md        # Fill out at project start
│   └── retro.md               # Fill out at project close
├── projects/                  # Small projects as subfolders
│   └── <slug>/                # project-spec.md, retro.md, code, README
├── digests/                   # Weekly scout digests archived as YYYY-MM-DD.md
├── scout/                     # Python package — the weekly idea scout
├── tests/                     # pytest tests for the scout
├── scripts/                   # Setup scripts (labels, project board)
├── .github/
│   ├── ISSUE_TEMPLATE/        # "Project idea" issue template
│   └── workflows/scout.yml    # GitHub Actions weekly run
└── .claude/commands/          # Slash commands (this directory)
```

For **larger projects** (need their own repo): create `projects/<slug>.pointer.md` with a link to the external repo instead of a full subfolder.

---

## Label taxonomy

| Label | Meaning |
|---|---|
| `type:sprint` | 1–3 days |
| `type:medium` | 2–4 weeks |
| `type:long` | Months-long flagship |
| `type:oss` | Contribution to another repo |
| `source:scout` | Found by the weekly scout |
| `source:me` | My own idea |
| `status:selected` | Chosen for the next sprint |
| `status:in-progress` | Currently being worked on |
| `status:done` | Completed |
| `status:dropped` | Abandoned with a reason |

---

## GitHub Projects board columns

Backlog → Selected → In progress → Done/Dropped

Move issues by updating their `status:*` label.

---

## Slash commands

### `/idea <text>`

Turn a one-line idea into a well-formed GitHub issue.

Steps:
1. Classify as `type:sprint`, `type:medium`, `type:long`, or `type:oss`.
2. Write a structured issue body: Why interesting · Rough 3-step plan · Relevant links.
3. Run `gh issue create --repo madyass/project-lab --title "..." --body "..." --label "type:...,source:me"`.
4. Report the issue URL.

### `/start <issue-number>`

Kick off a project from an existing idea issue.

Steps:
1. `gh issue view <number> --repo madyass/project-lab` to read the idea.
2. Ask the user: "Small project (folder here) or new repo?" before creating anything.
3. For a folder: create `projects/<slug>/`, copy `templates/project-spec.md` there, fill in the fields from the issue body.
4. For a new repo: remind the user to create it, then create `projects/<slug>.pointer.md` pointing to it.
5. Update the issue: add label `status:in-progress`, remove `status:selected` if present, add a comment with the project path/URL.

### `/close <project>`

Wrap up a project.

Steps:
1. Identify the project folder or pointer file from the argument.
2. Fill out `templates/retro.md` by asking the user: what worked, what didn't, results, next steps.
3. Write the completed retro to `projects/<slug>/retro.md`.
4. Update the project's own README.md with final results.
5. Append a row to the main `README.md` project table: `| name | type | done | link | one-line summary |`.
6. Ask the user: "Close as done or dropped?" (and ask for a drop reason if dropped).
7. `gh issue close <number> --repo madyass/project-lab --comment "..."` with the retro summary.
8. Update labels: add `status:done` or `status:dropped`, remove `status:in-progress`.

### `/review`

Monthly review of the idea board.

Steps:
1. `gh issue list --repo madyass/project-lab --state open --json number,title,labels,updatedAt` to fetch all open issues.
2. Identify **stale** items: open issues with no activity in the last 14 days.
3. List **in-progress** projects: issues with `status:in-progress`.
4. Output a markdown summary:
   - In-progress items and their age
   - Stale backlog items
   - Recommendation: 1–2 to drop, 1–2 to pick next (based on type, age, fit with current interests)
5. Do not close or modify anything automatically — present the summary and wait for instructions.

---

## Working rules

- **Ask before** creating remote repos, pushing, or changing anything outside this directory.
- **Ask before** starting a project (`/start`) whether it goes in this repo or its own.
- Keep dependencies minimal: `httpx`, `pyyaml`, `anthropic`. No new deps without asking.
- The `scout/state/seen.json` file is committed back by the GitHub Actions workflow after each run. Do not reset it manually without asking.
- When updating `README.md`'s project table, preserve the existing rows and append at the bottom.
