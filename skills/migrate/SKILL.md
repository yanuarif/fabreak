---
name: migrate
description: "fabreak entry: move a repository laid out for fabreak 0.10 or earlier (docs/superpowers/, CONTEXT.md) to the brief, PRD and TRD layout."
argument-hint: "[request]"
disable-model-invocation: true
---

# migrate

Entry `migrate` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `migrate` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

No brief on the default branch, and `docs/superpowers/`, `CONTEXT.md` or a `docs/prd/legacy-*.md` exists: a repository fabreak 0.10 or earlier worked in, a migration that stopped halfway, or a repository whose `docs/superpowers/` another plugin wrote. fabreak 0.11 reads only the new layout (`documents.md`), so the router sends every request here until this entry is done.

## Steps

1. **Inventory** — List what will move: every file under `docs/superpowers/` (plans, specs, the triage log, anything else), `CONTEXT.md`, and `docs/adr/`. Name any task worktree still open (`git worktree list`) and any open plan with its unchecked task count. One question in the question tool: migrate now; after the open tasks merge (board.md runs them first, then this entry again); or, when `docs/superpowers/` was written by another plugin and holds no fabreak plan, leave it as it is and run `takeover`. A migration that stopped halfway resumes at the first step whose Done does not hold. Done when the owner answered.
2. **Move** — In the main checkout (board.md, Record commits), with `git mv` so history follows each file:
   - `docs/superpowers/plans/<file>` → `docs/plans/<file>`, names kept. New sprints' plans are named `sprint-<NN>-<slug>.md` and sort after them, so the plan board keeps picking the newest. Under each plan's Goal line add `**PRD:** docs/prd/legacy-<spec file>`, the spec with the same date and slug; one question when none matches.
   - `docs/superpowers/specs/<file>` → `docs/prd/legacy-<file>`, with one line added under its title: `> Legacy: written before fabreak 0.11; product and technical content in one file.`
   - `docs/superpowers/triage.md` → `docs/triage.md`; when `docs/triage.md` already exists, the old log's lines go above its own and the old file is removed with `git rm`.
   - Anything else under `docs/superpowers/<path>` → `docs/<path>`; a name that already exists there stops the step with one question.
   Then replace every old path in tracked text files (`git grep -l 'docs/superpowers/'`), `CLAUDE.md` included, with its new path, and remove the empty `docs/superpowers/`. One record commit, "Move to the fabreak 0.11 layout", its body listing each move. Done when `git grep -n 'docs/superpowers/'` prints nothing and the commit exists.
3. **Retroactive TRD** — When `docs/trd.md` is not committed: dispatch `fabreak:fullstack-engineer` in the main checkout to draft it from the code, the legacy specs and `docs/adr/` (`agents/fullstack-engineer.md`, TRD and Other work): The actual design as the code is today, the Decisions table with one row per accepted ADR (a superseded ADR goes to History), and a list of fragile parts. Then `fabreak:security-engineer` adds the system-level threat model. Done when both are `done`.
4. **Retroactive brief** — When `docs/brief.md` is not committed: `sprint.md`, Brief, steps 1 to 3 only (the approval and commit are step 5 here), with the legacy specs, the plans and `CONTEXT.md` as context, asking the owner only what they cannot tell. `CONTEXT.md`'s glossary becomes the brief's Terms, word for word. The roadmap lists each finished plan as a done sprint (its legacy spec as the PRD), the open plan as the running sprint, and what the owner wants next. Done when the draft exists.
5. **Approval** — One interview round on the brief's summary and roadmap and the TRD's summary and fragile parts. Then one record commit with the brief, the TRD, its ADRs and `git rm CONTEXT.md` together, so the router sees the migration either done or not started. Done when the owner approved and the commit exists.
6. **Board** — The plan board now reads `docs/plans`: run the `board` command when one is running; its step 2 stops a board from fabreak 0.10 or earlier, whose `api` is older. Done when the board shows the plans, or when no board was running.

## Artifacts

The move commit, `docs/brief.md`, `docs/trd.md`, `docs/prd/legacy-*.md`, `docs/plans/`, `docs/triage.md`.

## Stop asking when

The owner answered the timing question and approved the brief and the TRD.

## Done when

`docs/superpowers/` and `CONTEXT.md` are gone, `git grep -n 'docs/superpowers/'` prints nothing, and `docs/brief.md` and `docs/trd.md` are committed. An open legacy plan keeps running: its tasks have no `Covers:` lines, so the spec check reads the legacy PRD its plan names (loop.md, step 2).
