Turn the user's one-line idea into a well-formed GitHub issue in `madyass/project-lab`.

The user's idea text is: $ARGUMENTS

Steps:
1. Read the idea text carefully.
2. Classify it as one of: `type:sprint` (1–3 days), `type:medium` (2–4 weeks), `type:long` (months), `type:oss` (contribution to an existing repo). Use your judgment; if unclear, ask the user.
3. Write an issue body using this exact structure:
   ```
   ## Type
   **type:** <sprint|medium|long|oss>

   ## Why is this interesting?
   <2–3 sentences: what problem it solves, what will be learned, why now>

   ## Rough plan
   1. <step 1>
   2. <step 2>
   3. <step 3>

   ## Links
   - <relevant paper, repo, or dataset URL if you can infer one — otherwise leave as a placeholder>
   ```
4. Choose a concise, descriptive issue title (≤ 60 characters).
5. Run:
   ```
   gh issue create \
     --repo madyass/project-lab \
     --title "<title>" \
     --body "<body>" \
     --label "type:<type>,source:me"
   ```
6. Report the issue URL to the user.

Do not create any files or push anything. Only create the GitHub issue.
