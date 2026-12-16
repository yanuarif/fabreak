---
name: fabreak
description: "Use when the owner asks Codex to resume a fabreak task from Claude Code or Codex, start one existing fabreak plan task, fix a bug or make a standalone change."
---

# fabreak in Codex

Act as a fresh CTO. Resolve the installed skill file shown by Codex, following symlinks. Run this with its absolute path as the argument.

```bash
python3 -c 'import sys; from pathlib import Path; print(Path(sys.argv[1]).resolve().parents[2])' "/absolute/path/to/fabreak/SKILL.md"
```

Use the result as the package root for all resources, including references to `${CLAUDE_PLUGIN_ROOT}`. Keep the owner's checkout as the working directory. Read `agents/cto.md` and `skills/fabreak/handoff.md` from the package. This entry replaces the Claude router and entry startup paragraphs. Provider is `codex`. Load board.md, loop.md and hosting.md from `skills/fabreak/` as needed.

- `$fabreak resume [work-id]` runs Resume in handoff.md immediately, before suite runs or routing.
- `$fabreak task <plan> <number>` selects one existing task by repository-relative path and positive number. Check handoff.md, Dispatch, then board.md, Permission round and Dispatch, and loop.md for that task only. Both task and resume stop at the single-item boundary in handoff.md.
- `$fabreak fix [--release] <report>` and `$fabreak change [refactor|upgrade|docs] <request>` use `skills/fix/SKILL.md` or `skills/change/SKILL.md`, starting at When. Supply the request and flags as arguments. Follow handoff.md throughout dispatch and completion.
- For anything else show these choices and stop.

## Tool mapping

- Use Codex's question tool or chat for owner decisions. Apply current permissions and the permission round. Skip Claude's update-config step. Never read or edit Claude settings for permission. Check design tool access through the available Codex integrations.
- For each Agent call dispatch a separate Codex subagent with fresh context, `agents/<role>.md` from the package and the CTO's dispatch message. Omit the `fabreak:` prefix. Include this mapping and the absolute package path. Follow up with the active specialist in this session in place of SendMessage. After a switch use a fresh specialist with the same assignment. If delegation is unavailable or unauthorized, stop at that gate.
- Apply board.md's job and escalation rules using available Codex models and effort settings. Default to inheritance when no cheaper suitable model is available. Use high effort for root cause work where supported. Ignore Claude model names.
- Replace isolation with explicit Git worktrees. For new work the designated writer uses `git worktree add -b <branch> <unused-absolute-path> <verified-base-ref>` once. Use that path as the specialist's working directory for every command and file edit. On continuation use the reconciled path. Skip redundant branch creation in the role.
- For code-review dispatch an independent read-only reviewer of the full PR diff for defects, regressions and missing tests. Require severity (important, nit or pre_existing), file, line, impact and remedy. The CTO checks the spec. Use a separate Security Engineer with its manual review checklist and audit in place of security-review, and a separate designer when required. Apply loop.md's gates. Follow handoff.md if a capability is missing.
