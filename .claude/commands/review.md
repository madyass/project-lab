Produce a monthly review of the project-lab idea board. Do not modify anything automatically.

Steps:
1. Fetch all open issues with full metadata:
   ```
   gh issue list --repo madyass/project-lab --state open --limit 100 \
     --json number,title,labels,updatedAt,createdAt
   ```
2. Also fetch recently closed issues (last 30 days) for context:
   ```
   gh issue list --repo madyass/project-lab --state closed --limit 20 \
     --json number,title,labels,closedAt
   ```
3. Classify the open issues by status label:
   - `status:in-progress`: active projects
   - `status:selected`: ready to start next
   - No status label (or only `source:*` / `type:*`): backlog
4. Identify **stale** items: open issues where `updatedAt` is more than 14 days ago.
5. Compute age for in-progress items (days since `createdAt`).
6. Output the following markdown report (print it, do not write to a file):

```
## Monthly Review — <today's date>

### In progress (<N> projects)
| # | Title | Type | Age |
|---|-------|------|-----|
...

### Selected (ready to start)
- #<n> <title> [<type>]
...

### Stale backlog (no activity in 14+ days)
- #<n> <title> [<type>] — last updated <date>
...

### Recently closed
- #<n> <title> [<status:done|dropped>]
...

### Recommendations
**Consider dropping (1–2):**
- #<n> <title> — Reason: <age, low relevance, superseded, etc.>

**Consider starting next (1–2):**
- #<n> <title> — Reason: <good fit with current interests, quick win, etc.>
```

7. After printing the report, say: "Let me know which items to act on and I'll run `/close` or `/start` for you."

Do not close, label, comment on, or modify any issue or file unless the user explicitly asks after seeing the report.
