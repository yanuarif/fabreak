# Fixtures

Five small synthetic repos for dry-running fabreak entries. They are plain directories, not git repos.

| Fixture | State | Entries to dry-run |
|---|---|---|
| `new-empty` | nothing but a `.gitkeep` | `new` |
| `greenfield-with-plan` | records under `docs/fabreak/` with a brief, Sprint 01's PRD, TRD and plan with unchecked tasks, the architecture TRD, a tiny todo API | `feature`, `fix`, a replan |
| `single-trd` | the same todo API with one `docs/trd.md` for the product, as fabreak 0.11 to 0.14 wrote it | `migrate` (the TRD split) |
| `legacy-layout` | the same todo API laid out for fabreak 0.10: `CONTEXT.md`, `docs/superpowers/specs/` and `docs/superpowers/plans/` | `migrate` |
| `legacy-no-context` | a legacy invoicing module with one passing test, no brief | `fix`, `takeover` |

## Running a dry run

1. Copy the fixture to a scratch folder and make it a repo:

   ```bash
   cp -R tests/fixtures/<name> /tmp/fabreak-dry/<name>
   cd /tmp/fabreak-dry/<name> && git init -q -b main && git add -A && git commit -q -m "fixture"
   ```

2. Run `$fabreak <entry>` in Codex or `/fabreak:<entry>` in Claude Code with a one-line request from a session (or a fresh subagent given the installed package and the relevant client entry) in that folder.
3. Stop at the first step that would modify the repo. Record the detected state, the skills invoked in order, and the stop point in `docs/dry-runs.md`.

The fixtures themselves stay unchanged.
