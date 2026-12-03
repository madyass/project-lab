Wrap up a project and update the main README table.

The project name or path is: $ARGUMENTS

Steps:
1. Locate the project: check `projects/<argument>/` for a folder, or `projects/<argument>.pointer.md` for a pointer. If neither exists, search `projects/` for a close match by name and ask the user to confirm.
2. Find the associated GitHub issue: look in `projects/<slug>/project-spec.md` for the issue number, or search:
   ```
   gh issue list --repo madyass/project-lab --state open --search "<slug>" --json number,title
   ```
3. **Ask the user two questions** (can be asked together):
   a. "What were the key results?" (free-form; will go in retro)
   b. "Close as `done` or `dropped`? (If dropped, reason?)"
4. Fill out `templates/retro.md` using the user's answers and your knowledge of the project spec. Write it to `projects/<slug>/retro.md`.
5. Update `projects/<slug>/README.md`: add a "Results" section at the bottom with a brief summary.
6. **Append a row** to the main `README.md` project table (the `| Project | Type | Status | Link | Summary |` table). Format:
   ```
   | [<title>](<link>) | <type> | done/dropped | [repo/folder](<path or url>) | <one-line summary> |
   ```
   Preserve all existing rows. Add the new row at the bottom before the closing newline.
7. Close the GitHub issue:
   ```
   gh issue close <number> --repo madyass/project-lab \
     --comment "Closed: <done|dropped>. <one sentence retro summary>"
   ```
8. Update labels:
   ```
   gh issue edit <number> --repo madyass/project-lab \
     --add-label "status:<done|dropped>" \
     --remove-label "status:in-progress"
   ```
9. Report what was updated.

Do not push or commit — only modify local files and update the GitHub issue.
