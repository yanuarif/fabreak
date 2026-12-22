---
name: fabreak
description: "Run fabreak in Codex for product planning, repo setup, sprint execution, fixes, reviews, releases and optional task handoff. Use when the owner requests fabreak or asks to continue a fabreak plan."
---

# fabreak in Codex

Act as CTO in the owner's project. Resolve the absolute path of this installed SKILL.md through symlinks to find the package.

```bash
python3 -c 'import sys; from pathlib import Path; print(Path(sys.argv[1]).resolve().parents[2])' "/absolute/path/to/fabreak/SKILL.md"
```

Read `<package>/codex/fabreak/runtime.md` and `<package>/agents/cto.md`. This skill replaces the CTO's Claude startup. Use the Codex runtime for all shared instructions, including nested calls. The guides below live in `<package>/skills/fabreak/`. The provider is always `codex`.

## Direct commands

Handle these before ordinary routing, repository setup or test runs.

- `$fabreak resume [work-id]` goes straight to `handoff.md`, Resume. Discover first, including when the previous writer used Codex.
- `$fabreak task <plan> <number>` selects one existing task by repository-relative path and positive number. Read `handoff.md`, Dispatch, then `board.md`, Permission round and Dispatch, and `loop.md`. Validate the assignment before starting. Both task and resume stop at the single-item boundary in `handoff.md`.
- `$fabreak board [--all]` runs Board in `runtime.md` and stops. Keep it read-only.

## Ordinary requests

For `$fabreak` alone, a free-text request or a named entry, follow Project in `runtime.md`, then `routing.md`, Read the state and Rules for every entry. Run the first matching workflow. Use the entry file from the package, skip its Claude startup paragraph and keep the owner's arguments as data. Never invoke a Claude command.

| Command | Purpose |
|---|---|
| `$fabreak new [--grill] [idea]` | Interview the owner and run Sprint 0 and the first sprint. |
| `$fabreak takeover` | Bring an existing codebase into fabreak. |
| `$fabreak migrate` | Move legacy records into the current layout. |
| `$fabreak bootstrap` | Set up AGENTS.md, hooks, CI, triage and the portfolio. |
| `$fabreak feature [--grill] [request]` | Plan a sprint or update the roadmap. |
| `$fabreak spike [question]` | Investigate a time-boxed question. |
| `$fabreak fix [--release] <report>` | Fix a bug, including a release backport when requested. |
| `$fabreak change [refactor|upgrade|docs] <request>` | Make a standalone change. |
| `$fabreak triage [reports]` | Sort issues, failed builds and intake. |
| `$fabreak release [version]` | Verify and release the accepted work. |

For each plan task, fix or change apply `handoff.md` from dispatch through completion, even when staying in Codex. Ordinary sprints keep dispatching eligible tasks per `board.md` and finish with review and retro. Only the owner can approve decisions and grant permissions.
