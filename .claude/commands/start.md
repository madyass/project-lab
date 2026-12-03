Kick off a project from an existing idea issue in `madyass/project-lab`.

The issue number is: $ARGUMENTS

Steps:
1. Fetch the issue:
   ```
   gh issue view <number> --repo madyass/project-lab --json title,body,labels
   ```
2. Read the title and body to understand the project scope.
3. **Ask the user**: "Should this project live as a folder in `projects/` here, or in its own separate repo?" Wait for the answer before creating anything.
4. Derive a slug from the issue title: lowercase, spaces → hyphens, remove special chars. Example: "Prompt injection classifier" → `prompt-injection-classifier`.
5. **If folder in this repo:**
   a. Create `projects/<slug>/`.
   b. Copy `templates/project-spec.md` to `projects/<slug>/project-spec.md`.
   c. Fill in the spec fields using information from the issue body:
      - Issue number, type (from label), today's date as start date.
      - Translate the issue's rough plan into the spec's "Rough plan" section.
      - Leave stack/DoD fields with reasonable placeholders based on the idea.
   d. Create a minimal `projects/<slug>/README.md` with the project title and a one-liner.
6. **If new repo:**
   a. Tell the user: "Create the repo at github.com/madyass/<slug>, then come back."
   b. Create `projects/<slug>.pointer.md` with:
      ```markdown
      # <title>
      **Repo:** https://github.com/madyass/<slug>
      **Issue:** #<number>
      **Started:** <today>
      ```
7. Update the issue:
   ```
   gh issue edit <number> --repo madyass/project-lab --add-label "status:in-progress" --remove-label "status:selected"
   gh issue comment <number> --repo madyass/project-lab --body "Started: <path or repo URL>"
   ```
8. Report what was created.

Do not push to any remote. Do not create a GitHub repo. Only modify local files and update the issue.
