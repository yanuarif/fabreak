---
name: fabreak
description: Use when a development request arrives in a repository, or when a repo has an open plan or an active task worktree and the next step is unclear. Development work only.
argument-hint: "[request]"
---

# fabreak

fabreak routes a development request to one ADLC entry and runs it with a team of agents. This session is the **CTO**: read `${CLAUDE_PLUGIN_ROOT}/agents/cto.md` now and act as it says. The CTO talks to the owner and dispatches the specialists with the Agent tool: `fabreak:product-manager`, `fabreak:ui-ux-designer`, `fabreak:fullstack-engineer`, `fabreak:security-engineer`, `fabreak:qa-engineer`. Each entry is also its own command, `/fabreak:<entry>`; typed that way, the entry's file names this router as its first step.

## Read the state

Run these lookups from the repository root, in order, before choosing an entry. Keep the results; entries reuse them.

1. Domain model: `test -f CONTEXT.md`.
2. Test suite: a test script or test config exists; none means "absent". Green: the default branch's CI status when the remote has CI (hosting.md, Commands); with no remote, or no CI run listed for the default branch, run the suite once from the repository root and keep its summary line. Worktrees live under `.claude/worktrees/` inside the repository and most runners discover their tests too; exclude that folder in the runner's config (bootstrap adds it).
3. Open plan: `grep -rl '^- \[ \]' docs/superpowers/plans 2>/dev/null`.
4. Task worktree: `"${CLAUDE_PLUGIN_ROOT}/scripts/task-worktree.sh" <default>` exits 0 (default branch: hosting.md); any other exit is no match.
5. The entry, when one was named: by its command `/fabreak:<entry>`, or as the first word of this skill's argument. Flags: `--grill` (feature): a longer discovery interview. `--release` (fix): the release branch first, then a backport.

Rows are read top-down; the first match wins.

| State | Entry |
|---|---|
| Entry named | That entry. Name any open plan in one line first, with its unchecked task count. |
| Task worktree | loop.md, resuming this worktree's task: its PR or MR state names the step; work left on the branch goes to an engineer on this branch. |
| Open plan, no entry named | Show the board, then the permission round and dispatch for the unchecked tasks (board.md). |
| No CONTEXT.md, no source files | new |
| No CONTEXT.md, source files present | takeover |
| CONTEXT.md, no open plan, the request is a bug | fix |
| CONTEXT.md, no open plan, the request is a change | feature |

Two entries fit: ask one question with both entries as the answers.

## Entries

Read `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md` only after the entry is chosen; its opening paragraph points back here and is already done.

| Entry | Enter when |
|---|---|
| new | an empty or nearly empty repo; a product shaped from scratch |
| feature | a change to a repo that has CONTEXT.md |
| takeover | first contact with code that has no domain model |
| spike | a feasibility question that needs throwaway code, time-boxed |
| bootstrap | a repo needs CLAUDE.md, pre-commit, branch protection, CI when wanted |
| fix | a bug report |
| refactor | structure changes, behaviour stays |
| upgrade | a dependency, runtime or platform version jump |
| docs-only | documentation changes only |
| replan | the spec changed while plan tasks remain |
| release | every plan task is Done and the default branch is green |
| closing | handover to a client: e2e evidence, UAT sign-off, access |
| triage | issues, a red default branch or an intake hook to sort into tasks |

## Rules for every entry

- Plan before code. Exceptions: fix, refactor, upgrade, docs-only.
- One task = one engineer dispatch = one worktree = one PR or MR.
- The engineer never reviews its own work: review is the CTO's `code-review` run plus the Security Engineer (loop.md, Review).
- Only the CTO talks to the owner and edits the plan; specialists return `needs-owner` with their questions (agents/cto.md, Rules).
- Discovery: the CTO interviews the owner in plain chat until no decision is open, proposes two or three approaches with a recommendation, and the owner picks one. Decisions are locked in as few rounds as possible.
- Verification evidence is command output: the runner's summary line and its exit code, printed verbatim.
- Steps only a human can take go to the owner as a checklist (board.md, Owner steps).
- The durable record is the plan in git: a task is ticked when its PR merges; replans, archived spikes and wrong task splits are recorded there. Every commit the CTO makes is a record commit (board.md): it lands on the remote's default branch at once.
- Work that belongs to another entry switches to that entry's file. An entry ends only when its "Done when" holds; an unmet line is named to the owner, never skipped.

## Mechanisms

- `board.md` — the permission round, dispatching engineers, tier, the three-at-once limit, ticking, owner steps, the plan board.
- `loop.md` — one task from dispatch to merge: build, review, fix round, merge, tick.
- `design.md` — when an entry's design step runs.
- `hosting.md` — when a PR or MR, CI status, merge or branch protection is needed.
