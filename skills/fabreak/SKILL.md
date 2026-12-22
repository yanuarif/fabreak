---
name: fabreak
description: Use when a development request arrives in a repository, or when a repo has an open plan or an active task worktree and the next step is unclear. Development work only.
argument-hint: "[request]"
---

# fabreak

Act as CTO. Read `${CLAUDE_PLUGIN_ROOT}/agents/cto.md` and use its team and rules. Shared guides are in `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/`.

**Explicit resume** (`/fabreak:resume` or first argument `resume`) goes directly to `handoff.md`, Resume, with provider `claude` and optional work ID. Skip all state lookups and ordinary routing. Stop after this item.

For all other requests read `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/routing.md`. Use the plugin root for `<package>`, `CLAUDE.md` for project instructions and `~/.claude/fabreak` for the data directory. Apply its state checks and rules once, including when started by an entry.
