---
name: fabreak
description: Use when a development request arrives in a repository, or when a repo has an open plan or an active task worktree and the next step is unclear. Development work only.
argument-hint: "[request]"
---

# fabreak

fabreak routes a development request to one ADLC entry and runs it with a team of agents. This session is the **CTO**: read `${CLAUDE_PLUGIN_ROOT}/agents/cto.md` now and act as it says. The CTO talks to the owner and dispatches the specialists with the Agent tool: `fabreak:product-manager`, `fabreak:ui-ux-designer`, `fabreak:fullstack-engineer`, `fabreak:security-engineer`, `fabreak:qa-engineer`. Each entry is also its own command, `/fabreak:<entry>`; typed that way, the entry's file names this router as its first step.

## Read the state

Run these lookups from the repository root, in order, before choosing an entry. Keep the results; entries reuse them.

1. Brief and architecture TRD: committed on the default branch, `git cat-file -e <ref>:docs/brief.md` (and `docs/trd/sprint-00-architecture.md`), where `<ref>` is `origin/<default>` after `git fetch` when there is a remote, else `<default>`; a draft does not count, and a task worktree cut before a migration reads the same as the main checkout. Legacy layout: no brief, and `docs/superpowers/`, `CONTEXT.md` or a `docs/prd/legacy-*.md` exists; or `git cat-file -e <ref>:docs/trd.md` succeeds (one TRD per product, fabreak 0.11 to 0.14). Sprint under review: the newest `docs/prd/sprint-*.md` reads `Status: approved` and its plan is all ticked.
2. Test suite: a test script or test config exists; none means "absent". Green: the default branch's CI status when the remote has CI (hosting.md, Commands); with no remote, or no CI run listed for the default branch, run the suite once from the repository root and keep its summary line. Worktrees live under `.claude/worktrees/` inside the repository and most runners discover their tests too; exclude that folder in the runner's config (bootstrap adds it).
3. Open plan: `grep -rl '^- \[ \]' docs/plans 2>/dev/null`.
4. Task worktree: `"${CLAUDE_PLUGIN_ROOT}/scripts/task-worktree.sh" <default>` exits 0 (default branch: hosting.md); any other exit is no match.
5. The entry, when one was named: by its command `/fabreak:<entry>`, or as the first word of this skill's argument; a first word `refactor`, `upgrade` or `docs` names `change` with that kind. Flags: `--grill` (new, feature): the CTO challenges each Q&A answer before accepting it. `--release` (fix): the release branch first, then a backport.

Rows are read top-down; the first match wins.

| State | Entry |
|---|---|
| Legacy layout | migrate, whatever entry was named (its step 1 may let open tasks finish first). |
| Brief, no architecture TRD, the named entry is not spike or bootstrap | new, resuming at Sprint 0. |
| Open plan, the request blocks the running sprint and changes its PRD | sprint.md, Replan, whatever entry was named, in a task worktree too. |
| Entry named | That entry. Name any open plan in one line first, with its unchecked task count. |
| Task worktree | loop.md, resuming this worktree's task: its PR or MR state names the step; work left on the branch goes to an engineer on this branch. |
| The request is a bug | fix |
| The request is a refactor, an upgrade or docs only | change |
| Open plan or sprint under review, the request is new behaviour | feature, step 1 only: the request goes to the brief's roadmap for a later sprint. Then the Open plan or Sprint under review row below, so the running sprint keeps its scope. |
| Open plan | Show the board, then the permission round and dispatch for the unchecked tasks (board.md). |
| Sprint under review | sprint.md, Review, then Retro. |
| No brief, no source files | new |
| No brief, source files present | takeover |
| Brief, the request is new behaviour | feature |

Two entries fit: ask one question with both entries as the answers.

## Entries

Read `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md` only after the entry is chosen; its opening paragraph points back here and is already done.

| Entry | Enter when |
|---|---|
| new | an empty or nearly empty repo: brief, Sprint 0, Sprint 1 |
| feature | the next sprint of a product that has a brief; while a sprint runs, new behaviour onto its roadmap |
| takeover | first contact with code that has no brief |
| spike | a feasibility question that needs throwaway code, time-boxed |
| bootstrap | a repo needs CLAUDE.md, pre-commit, branch protection, CI when wanted |
| fix | a bug report |
| change | one change without a plan: a refactor, a dependency or platform upgrade, or docs only |
| release | every plan task is Done and the default branch is green |
| triage | issues, a red default branch or an intake hook to sort into tasks |
| migrate | the legacy layout: fabreak 0.10 or earlier, one `docs/trd.md` from fabreak 0.11 to 0.14, or `docs/superpowers/` from another plugin |

## Rules for every entry

- Plan before code. Exceptions: fix and change.
- One task = one engineer dispatch = one worktree = one PR or MR.
- The engineer never reviews its own work: review is the CTO's `code-review` run and spec check, the Security Engineer, and the designer for screens (loop.md, Review).
- Only the CTO talks to the owner and edits the plan; specialists return `needs-owner` with their questions (agents/cto.md, Rules).
- Documents: the brief (CTO), one PRD per sprint (Product Manager), the architecture TRD from Sprint 0 and one sprint TRD per sprint (Fullstack Engineer), ADRs for reference, one plan per sprint; templates in `documents.md`. The owner reads the brief, the PRD and the sprint TRD. A sprint is one PRD, not a time box (`sprint.md`).
- Verification evidence is command output: the runner's summary line and its exit code, printed verbatim.
- Steps only a human can take go to the owner as a checklist (board.md, Owner steps).
- The durable record is the plan in git: a task is ticked when its PR merges; replans, archived spikes and wrong task splits are recorded there. Every commit the CTO makes is a record commit (board.md): it lands on the remote's default branch at once.
- Work that belongs to another entry switches to that entry's file. An entry ends only when its "Done when" holds; an unmet line is named to the owner, never skipped.

## Mechanisms

- `documents.md` — the templates: input, brief, PRD, architecture TRD, sprint TRD, ADR, plan.
- `sprint.md` — the brief, Sprint 0, and a sprint's planning, build, replan, review, retro.
- `board.md` — record commits, permissions, dispatch, tier, ticking, owner steps, the plan board.
- `loop.md` — one task: build, review, fix round, merge, tick.
- `design.md` — when an entry's design step runs.
- `hosting.md` — when a PR or MR, CI status, merge or branch protection is needed.
