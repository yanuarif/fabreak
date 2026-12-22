---
name: spike
description: "fabreak entry: a feasibility question that needs throwaway code, time-boxed."
argument-hint: "[question]"
disable-model-invocation: true
---

# spike

Entry `spike` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `spike` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

A feasibility or design question that only throwaway code answers, inside a time box. Called from the brief Q&A, Sprint 0, a TRD draft that meets a question only code answers, or on its own.

## Steps

1. **Question** — Write the question and the time box (hours, at most one day) in one line. Done when the owner has both.
2. **Lookup** — When a primary source may answer it without code, an engineer looks it up read-only (`skills/fabreak/roles/fullstack-engineer.md`, Code map or lookup); findings to `docs/fabreak/research/`. A settled answer skips to step 4.
3. **Prototype** — The permission round (board.md), then one `fabreak:fullstack-engineer` in a worktree with the spike instruction: branch `spike/<question-slug>`, the time box, throwaway. For a UI question, the designer draws the variations once they exist (`design.md`, Sprint screens, the spike paragraph): one artboard per variation, and the owner picks one. Done when the engineer reports what the prototype proved, and for UI the pick and the design reference are written.
4. **ADR** — Dispatch `fabreak:fullstack-engineer` in the main checkout (`skills/fabreak/roles/fullstack-engineer.md`, TRD): the answer becomes an ADR in `docs/fabreak/adr/` with the decision, the alternatives tried and the spike's evidence (the design reference and the picked artboard for a UI question), and a row in the architecture TRD's Decisions table, never in a sprint TRD's New decisions, even when a sprint TRD draft asked the question. Before the architecture TRD exists (brief Q&A, Sprint 0), the ADR numbers from `0002`, since `0001` is the stack's, and Sprint 0's architecture TRD enters its row. The owner approves it as an interview round; record commit. Done when the commit exists.
5. **Archive** — `git tag archive/spike-<slug> spike/<slug>` and push the tag, then `git worktree remove <engineer's worktree>` and delete the branch. In the ADR, add "spike archived: `archive/spike-<slug>`"; when a running plan is affected, note the ADR next to its tasks.

## Artifacts

`docs/fabreak/adr/NNNN-<decision>.md`, `docs/fabreak/research/` when used, the architecture TRD's Decisions row, the design for a UI question, the archive tag.

## Stop asking when

The question and the time box are written. Inside the box the spike runs on its own; at the box's end it reports what it has.

## Done when

The ADR and its Decisions row are committed and the branch is archived.
