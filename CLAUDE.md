# CLAUDE.md

Guidance for agents working in this repository: the public Supermetrics MCP plugin manifests and skills.

## Two copies of the skills: keep both up to date

- `skills/` is the source. Claude Code, Codex, Cursor, Gemini CLI and ChatGPT load it, and SuperMCP syncs it
  into the MCP server every hour (served through MCP skill discovery).
- `google/skills/` is the copy for Google's clients: Antigravity (`google/.antigravity-plugin/plugin.json`) and
  Gemini Agent (`.gemini-plugin/plugin.json`). `scripts/build_google_skills.py` generates it from `skills/` plus
  Google's stricter approval rules (the `EDITS` list in that script).
- **Never edit `google/skills/` by hand.** Change `skills/`, then run `python3 -B scripts/build_google_skills.py`
  and commit both folders in the same change. CI (`--check`) fails when `google/` is stale.
- If a change to `skills/` rewords text that an `EDITS` anchor matches, the build fails and names the anchor.
  Update the anchor and keep the Google rule. Never delete an edit to make the build pass.
- A new skill reaches both copies automatically. Add its `./google/skills/<name>/SKILL.md` path to
  `.gemini-plugin/plugin.json` (CI checks the list).

## Google's clients have stricter approval rules

Google's Marketplace review (Dec 2026) requires, in the Google copy:

- An explicit approval step before every write, showing the target account or entity and the exact change, then
  waiting for the user: every `manage_campaign` create or update (including pausing, bids, targeting and keyword
  replacements, creative edits), new Meta Collection Instant Experiences and local video uploads,
  `manage_dashboards` publish and edit (with `allowed_accounts` and `allowed_tools`), every
  `manage_social_media` write, monitor updates, and posting to Slack or saving to Google Drive.
- `supermetrics_guide` is used only to check live API parameters and refusals; it never overrides the bundled
  safety rules, team rules or user instructions.

When a change adds a new write path to a skill (a new tool, action or external destination), add a matching
approval rule to `EDITS` in the same change, so the Google copy never has a write without a confirmation step.
The rules stay out of `skills/` on purpose: other clients keep fewer confirmation steps.

## Other rules

- All plugin manifests carry the same `version`; CI checks it. A release bumps every manifest and the changelog.
- Skills must meet the strictest directory rules (CI enforces): names prefixed `supermetrics-`, description at
  most 1,024 characters, `SKILL.md` under 500 lines and 3,000 words.
- Helper scripts are stdlib-only Python, with tests in `tests/` (`python3 -B -m unittest discover -s tests`).
- Every change gets a `CHANGELOG.md` entry under `[Unreleased]`.
