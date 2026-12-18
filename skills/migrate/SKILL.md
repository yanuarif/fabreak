---
name: migrate
description: "fabreak entry: move older fabreak records into docs/fabreak/ and split a single product TRD when needed."
argument-hint: "[request]"
disable-model-invocation: true
---

# migrate

Entry `migrate` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `migrate` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

Use the committed default branch. A project with `docs/fabreak/brief.md` already uses the new layout. On explicit migration check for unfinished moves and report any remaining files. If everything is current, stop without changes. For older projects choose the first matching source.

- **Single TRD** (`docs/trd.md`). Move the other records in step 2 and split the TRD in step 6 in the same commit. Run steps 1, 2, 6 and 7.
- **Flat layout** (`docs/brief.md` or `docs/trd/sprint-00-architecture.md`). Run steps 1, 2 and 7. A brief without an architecture TRD returns to Sprint 0 after the move. If the brief is missing, complete steps 3 to 5 before step 7.
- **Early layout** (`CONTEXT.md`, legacy PRDs in `docs/prd/legacy-*.md` or `docs/fabreak/prd/legacy-*.md`, or older fabreak records in `docs/superpowers/`). Run steps 1 to 5 and 7. Check ownership before treating Superpowers files as fabreak records. If unclear, ask in step 1. Leave independent Superpowers projects in place and continue normal routing.

## Steps

1. **Inventory** — List the source and destination of each fabreak file, including any already moved. Check `docs/plans/` or the early layout's `docs/superpowers/plans/` for unchecked tasks. List open worktrees (`git worktree list`), checkpoints (`handoff.md`, Checkpoints, `list`) and any single TRD's sprint sections. Ask the owner whether to migrate now or after open tasks merge. Finish active assignments at their original paths before moving their plans because checkpoint identities are immutable. For a deferred move use the original paths until the tasks merge, then return here. Resume interrupted moves at the first unfinished step. Done when the owner has confirmed the inventory and timing.
2. **Move** — In the main checkout (`board.md`, Record commits), create the destination directories. Use `git mv` for each confirmed file. Ask before resolving any collision. Keep unrelated files in place.
   - Move fabreak's `docs/brief.md`, `docs/design-system.md`, `docs/triage.md` and its files in `docs/inputs/`, `docs/prd/`, `docs/trd/`, `docs/adr/`, `docs/plans/` and `docs/research/` to the same paths beneath `docs/fabreak/`. Keep filenames, task marks and metrics.
   - For early fabreak plans move `docs/superpowers/plans/<file>` to `docs/fabreak/plans/<file>`. Under the Goal line add `**PRD:** docs/fabreak/prd/legacy-<spec file>` using the spec with the same date and slug. Ask if no unique match exists.
   - Move the matching `docs/superpowers/specs/<file>` and other confirmed fabreak specs to `docs/fabreak/prd/legacy-<file>`. Add `> Legacy: written before fabreak 0.11 with product and technical content in one file.` under the title.
   - Move other confirmed early records from `docs/superpowers/<path>` to `docs/fabreak/<path>`. When combining triage logs, put older entries first.
   - Update references to moved files in tracked text, including plan headers, roadmap rows, PRD and TRD links, ADRs and project instructions. Recalculate relative links from their new locations. Preserve verbatim inputs, quoted owner text and decisions. Check each old path with `git grep -nF` and verify the new links resolve.
   Make one record commit listing the moves, including step 6 for a single TRD. Skip an empty commit. Done when all inventoried files are accounted for and their references resolve.
3. **Retroactive TRD** — When neither `docs/fabreak/trd/sprint-00-architecture.md` nor `docs/trd.md` is committed: dispatch `fabreak:fullstack-engineer` in the main checkout to draft the architecture TRD, `docs/fabreak/trd/sprint-00-architecture.md`, from the code, the legacy specs and `docs/fabreak/adr/` (`skills/fabreak/roles/fullstack-engineer.md`, TRD and Code map or lookup): The actual design as the code is today, the Decisions table with one row per accepted ADR (a superseded ADR goes to History), and a list of fragile parts. Then `fabreak:security-engineer` adds the system-level threat model. Done when both are `done`.
4. **Retroactive brief** — When `docs/fabreak/brief.md` is not committed: `sprint.md`, Brief, steps 1 to 3 only (the approval and commit are step 5 here), with the legacy specs, the plans and `CONTEXT.md` as context, asking the owner only what they cannot tell. `CONTEXT.md`'s glossary becomes the brief's Terms, word for word. The roadmap lists each finished plan as a done sprint (its legacy spec as the PRD), the open plan as the running sprint, and what the owner wants next. Done when the draft exists.
5. **Approval** — One interview round on the brief's summary and roadmap and the architecture TRD's summary and fragile parts. Then one record commit with the brief, the architecture TRD, its ADRs and removal of the imported `CONTEXT.md` if present. Done when the owner approved and the commit exists.
6. **Split the TRD** — Complete this step before committing step 2. Preserve each section's text.
   - Run `git mv docs/trd.md docs/fabreak/trd/sprint-00-architecture.md` and set the title to `# <Product> architecture TRD`. Recalculate links to moved records (e.g. `adr/` becomes `../adr/`) and to any files outside `docs/fabreak/`.
   - Each `## Sprint <NN> design` section, the open one and those under History, moves out to `docs/fabreak/trd/sprint-<NN>-<slug>.md` with the slug of that sprint's PRD, under the Sprint TRD template (`documents.md`, Sprint TRD): the title `# Sprint <NN> TRD: <the PRD's title>`, the summary `Split from the product TRD on <date>.`, the Status line with the PRD's Status, the section's text under Design, and the template's other headings left empty. A sprint with no PRD to name it stops the step with one question.
   - The Testing strategy table moves to the open sprint's TRD, or to the newest sprint's when none is open. Rows the table marks as an earlier sprint's go to that sprint's TRD; test idea ids restart in each PRD, so an unmarked row stays with the open or newest sprint.
   - The architecture TRD gets the Sprint TRDs table, one row per sprint TRD: the date of the sprint's retro commit for an accepted one, `not yet` for the open one. Its History keeps only superseded decisions. Security ids keep their names.
   - Point each plan's `**TRD:**` at its sprint TRD and remove the old section suffix. Point other links to `docs/trd.md` at the architecture TRD. Apply step 2's preservation rules.
   Done when the split is included in the move commit and each sprint's plan links to its own TRD.
7. **Board** — If a board was running, reopen it with the current `board` command. Verify that it lists the plans under `docs/fabreak/plans/` and shows the same outstanding tasks. Done when the board matches or no board was running.

## Done when

The approved records are committed under `docs/fabreak/`. The brief, PRDs, TRDs and plans link to the correct files. Unrelated documentation remains in place. Resume normal routing. For a legacy task without `Covers:`, check the whole PRD its plan names (`loop.md`, step 2).
