# Agent team

Date: 2026-12-07. Version 0.10.0.

## Why

fabreak's roles were skills from two other plugins (superpowers and mattpocock-skills), and every task ran as its own app session. The owner's team found the result hard to read: a step said "invoke X", and what X did lived in another repository. The owner asked for a team of Claude Code agents instead, modelled on a studio plugin where one main agent dispatches specialist subagents and only the main agent talks to the owner.

## Decisions (owner, one round)

| Question | Answer |
|---|---|
| How the agents fit the task mechanism | Like the studio plugin: the CTO is the main agent; specialists are plugin subagents dispatched with the Agent tool. No task sessions. |
| superpowers and mattpocock-skills | Removed. Each agent carries its own instructions, written in its file. |
| Who interviews the owner | The CTO asks; PM and Designer do the writing and the canvas from the answers. |
| QA scope | Closing only (e2e evidence and UAT scripts). A Security Engineer agent is added. Code review uses Claude Code's built-in `code-review` skill. |

## Decided without a question

- The team: `cto` (CTO / VP Engineering, orchestrator), `product-manager`, `fullstack-engineer`, `ui-ux-designer`, `qa-engineer`, `security-engineer`, in `agents/`.
- The CTO is the session where a `/fabreak` command was typed: the router tells it to read `agents/cto.md`. `claude --agent fabreak:cto` starts a session as the CTO directly.
- Specialists cannot ask the owner anything. A specialist that needs an answer returns `needs-owner` with its questions; the CTO asks and continues the same agent with `SendMessage`.
- Every specialist ends with one JSON object (status, summary, facts, assumptions, blockers, questions, deliverables, evidence, findings, for_the_plan), so the CTO reads results the same way every time.
- Engineers run in their own git worktree (`isolation: "worktree"`), on a branch `task-<n>-<slug>` cut from the default branch, at most three at once, in the background. The plan board still finds them by branch number and by the progress file.
- Review per pull request: the CTO runs the built-in `code-review` skill on the PR (findings rated `important` are load-bearing) and checks the diff against the task text; the Security Engineer reviews the same diff and runs the dependency audit (critical and high are load-bearing). One fix round goes back to the same engineer; a task still failing after two rounds goes to the owner.
- The CTO merges, after the gates and with the merge permission the owner granted in the permission round. It ticks the task and writes the `Metrics:` line itself.
- The human-step wizard script is replaced by an owner checklist the CTO writes in its message: each stage, the URL, what to click, the values, the decisions.
- frontend-design is dropped as a dependency; the Designer's canvas is the design and the engineer builds against it.
- The folders stay `docs/superpowers/specs` and `docs/superpowers/plans`, so existing repositories and the plan board keep working; renaming them is a later change.

## What changes

- New: `agents/*.md`, six files.
- Rewritten: the router (`skills/fabreak/SKILL.md`), `loop.md` (one task from dispatch to tick), `board.md` (permission round, dispatch, tier, parallel limit, Done), `design.md` (the Designer builds the canvas), `hosting.md` (owner checklist instead of the wizard), every entry, README, CONTRIBUTING, the manifests.
- Unchanged: `scripts/plan-board.py`, `scripts/task-worktree.sh`, the tests.

## Not covered

- The ADLC chart (`docs/adlc.svg`) still names the old skills; it is redrawn in a separate change.
- Untested until a live run: background engineers asking for permissions, the worktree branch the Agent tool creates, `code-review` on a PR number from the main agent, and the Designer reaching the canvas tools from a subagent.
