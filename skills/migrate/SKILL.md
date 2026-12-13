---
name: migrate
description: "fabreak entry: move a repository laid out for fabreak 0.14 or earlier to the brief, PRD and per-sprint TRD layout."
argument-hint: "[request]"
disable-model-invocation: true
---

# migrate

Entry `migrate` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `migrate` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

Either of two layouts:

- **fabreak 0.10 or earlier**: no brief on the default branch, and `docs/superpowers/`, `CONTEXT.md` or a `docs/prd/legacy-*.md` exists: a repository fabreak 0.10 or earlier worked in, a migration that stopped halfway, or a repository whose `docs/superpowers/` another plugin wrote. Steps 1 to 5, then 7.
- **One TRD per product, fabreak 0.11 to 0.14**: `docs/trd.md` is committed. Steps 1, 6 and 7.

fabreak reads only the current layout (`documents.md`), so the router sends every request here until this entry is done.

## Steps

1. **Inventory** — List what will move: every file under `docs/superpowers/` (plans, specs, the triage log, anything else), `CONTEXT.md`, and `docs/adr/`; or `docs/trd.md` with each of its `Sprint <NN> design` sections. Name any task worktree still open (`git worktree list`) and any open plan with its unchecked task count. One question in the question tool: migrate now; after the open tasks merge (board.md runs them first, then this entry again); or, when `docs/superpowers/` was written by another plugin and holds no fabreak plan, leave it as it is and run `takeover`. A migration that stopped halfway resumes at the first step of its layout's list (When) whose Done does not hold. Done when the owner answered.
2. **Move** — In the main checkout (board.md, Record commits), with `git mv` so history follows each file:
   - `docs/superpowers/plans/<file>` → `docs/plans/<file>`, names kept. New sprints' plans are named `sprint-<NN>-<slug>.md` and sort after them, so the plan board keeps picking the newest. Under each plan's Goal line add `**PRD:** docs/prd/legacy-<spec file>`, the spec with the same date and slug; one question when none matches.
   - `docs/superpowers/specs/<file>` → `docs/prd/legacy-<file>`, with one line added under its title: `> Legacy: written before fabreak 0.11; product and technical content in one file.`
   - `docs/superpowers/triage.md` → `docs/triage.md`; when `docs/triage.md` already exists, the old log's lines go above its own and the old file is removed with `git rm`.
   - Anything else under `docs/superpowers/<path>` → `docs/<path>`; a name that already exists there stops the step with one question.
   Then replace every old path in tracked text files (`git grep -l 'docs/superpowers/'`), `CLAUDE.md` included, with its new path, and remove the empty `docs/superpowers/`. One record commit, "Move to the fabreak layout", its body listing each move. Done when `git grep -n 'docs/superpowers/'` prints nothing and the commit exists.
3. **Retroactive TRD** — When neither `docs/trd/sprint-00-architecture.md` nor `docs/trd.md` is committed: dispatch `fabreak:fullstack-engineer` in the main checkout to draft the architecture TRD, `docs/trd/sprint-00-architecture.md`, from the code, the legacy specs and `docs/adr/` (`agents/fullstack-engineer.md`, TRD and Other work): The actual design as the code is today, the Decisions table with one row per accepted ADR (a superseded ADR goes to History), and a list of fragile parts. Then `fabreak:security-engineer` adds the system-level threat model. Done when both are `done`.
4. **Retroactive brief** — When `docs/brief.md` is not committed: `sprint.md`, Brief, steps 1 to 3 only (the approval and commit are step 5 here), with the legacy specs, the plans and `CONTEXT.md` as context, asking the owner only what they cannot tell. `CONTEXT.md`'s glossary becomes the brief's Terms, word for word. The roadmap lists each finished plan as a done sprint (its legacy spec as the PRD), the open plan as the running sprint, and what the owner wants next. Done when the draft exists.
5. **Approval** — One interview round on the brief's summary and roadmap and the architecture TRD's summary and fragile parts. Then one record commit with the brief, the architecture TRD, its ADRs and `git rm CONTEXT.md` together, so the router sees the migration either done or not started. Done when the owner approved and the commit exists.
6. **Split the TRD** — When `docs/trd.md` is committed. A move, not a rewrite: the CTO does it in the main checkout (board.md, Record commits), and every section keeps its text.
   - `git mv docs/trd.md docs/trd/sprint-00-architecture.md`, its title `# <Product> architecture TRD`. Relative links in every moved text gain one `../` (`adr/` becomes `../adr/`, `prd/` becomes `../prd/`), since the files now sit in `docs/trd/`.
   - Each `## Sprint <NN> design` section, the open one and those under History, moves out to `docs/trd/sprint-<NN>-<slug>.md` with the slug of that sprint's PRD, under the Sprint TRD template (`documents.md`, Sprint TRD): the title `# Sprint <NN> TRD: <the PRD's title>`, the summary `Split from docs/trd.md on <date>.`, the Status line with the PRD's Status, the section's text under Design, and the template's other headings left empty. A sprint with no PRD to name it stops the step with one question.
   - The Testing strategy table moves to the open sprint's TRD, or to the newest sprint's when none is open. Rows the table marks as an earlier sprint's go to that sprint's TRD; test idea ids restart in each PRD, so an unmarked row stays with the open or newest sprint.
   - The architecture TRD gets the Sprint TRDs table, one row per sprint TRD: the date of the sprint's retro commit for an accepted one, `not yet` for the open one. Its History keeps only superseded decisions. Security ids keep their names.
   - Each plan's `**TRD:**` line becomes the path of its sprint TRD, nothing after it. Any other `docs/trd.md` in tracked text files outside `docs/inputs/` and `docs/prd/` (`git grep -l 'docs/trd\.md' -- . ':!docs/inputs' ':!docs/prd'`, `CLAUDE.md` and the ADRs included: a path is not the decision) points at the architecture TRD. The owner's inputs and the PRDs stay as written.
   One record commit, "Split the TRD per sprint", its body listing each file; one line to the owner naming the files. Done when `git grep -n 'docs/trd\.md' -- . ':!docs/inputs' ':!docs/prd'` prints nothing and the commit exists.
7. **Board** — The plan board now reads `docs/plans`: run the `board` command when one is running; its step 2 stops a board from fabreak 0.10 or earlier, whose `api` is older. Done when the board shows the plans, or when no board was running.

## Artifacts

The move commit, `docs/brief.md`, `docs/trd/sprint-00-architecture.md`, the sprint TRDs a split wrote, `docs/prd/legacy-*.md`, `docs/plans/`, `docs/triage.md`.

## Stop asking when

The owner answered the timing question, and for a fabreak 0.10 layout approved the brief and the architecture TRD; in a split, a sprint with no PRD to name it was answered.

## Done when

`docs/superpowers/`, `CONTEXT.md` and `docs/trd.md` are gone, `git grep -n 'docs/superpowers/'` and `git grep -n 'docs/trd\.md' -- . ':!docs/inputs' ':!docs/prd'` print nothing, and `docs/brief.md` and `docs/trd/sprint-00-architecture.md` are committed. An open legacy plan keeps running: its tasks have no `Covers:` lines, so the spec check reads the legacy PRD its plan names (loop.md, step 2).
