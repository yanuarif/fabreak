---
name: takeover
description: "fabreak entry: first contact with code that has no brief."
argument-hint: "[request]"
disable-model-invocation: true
---

# takeover

Entry `takeover` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `takeover` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

First contact with code that fabreak has not seen: no `docs/fabreak/brief.md`, source files present, no legacy layout (that is `migrate`). The repo stays on the owner's hosting; hosting.md detects it.

## Steps

1. **Code map and retroactive architecture TRD** — Dispatch `fabreak:fullstack-engineer` without a worktree, in the main checkout, read-only on the code, with the question "What does this codebase do, and how is it built, tested and run?" and the instruction to draft a retroactive architecture TRD (`skills/fabreak/roles/fullstack-engineer.md`, Code map or lookup): `docs/fabreak/research/<date>-codebase-map.md`, `docs/fabreak/trd/sprint-00-architecture.md` with The actual design as the code is today, its Seams and its Fragile parts, and retroactive ADRs for decisions visible in the code. Then `fabreak:security-engineer` adds the system-level threat model (`skills/fabreak/roles/security-engineer.md`, Threat model). Done when both are `done`.
2. **Retroactive brief** — `sprint.md`, Brief, steps 1 to 3 only (its approval and commit come with the architecture TRD's in step 3), with the code map as context: the owner's input, a Q&A that asks what the code cannot tell (who uses it, what matters now, what is wrong), Terms taken from the code's own words, and a roadmap whose first rows address the fragile parts the owner wants fixed. Done when the brief draft exists.
3. **Approval** — An interview round on the brief's summary and roadmap and the architecture TRD's summary and its list of fragile parts. One record commit of the input, the map, the architecture TRD, the ADRs and the brief, so the router never sees a brief without its architecture TRD. Done when the owner approved.
4. **Bootstrap** — The `bootstrap` entry: `CLAUDE.md`, the CI question, pre-commit and the owner steps.
5. **Characterization tests** — One question: "One task per module; the modules are <list from the architecture TRD's Seams>. Confirm?" Then the permission round and one engineer per module (board.md), each writing tests at its seams that lock today's behaviour, without changing source files. Spec for the spec check: "behaviour unchanged: the tests describe what the code does today". Wait until the suite is green on the default branch (state check 2; a local run counts when there is no remote). Done when every module's task has merged.
6. **The first sprint** — The `feature` entry for the roadmap's first row.

## Artifacts

`docs/fabreak/research/`, `docs/fabreak/inputs/`, `docs/fabreak/brief.md`, `docs/fabreak/trd/sprint-00-architecture.md`, `docs/fabreak/adr/`, `CLAUDE.md`, the characterization suite, the first sprint's PRD, TRD and plan.

## Stop asking when

The brief and the architecture TRD are approved and the module list is confirmed; then the first sprint's own approvals.

## Done when

The brief, the architecture TRD and `CLAUDE.md` exist, the characterization suite is green on the default branch, and the first sprint's plan is committed.
