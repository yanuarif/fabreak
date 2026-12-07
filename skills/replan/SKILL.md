---
name: replan
description: "fabreak entry: the running sprint's PRD changed while plan tasks remain."
argument-hint: "[what changed]"
disable-model-invocation: true
---

# replan

Entry `replan` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `replan` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

Something blocks the running sprint and changes its PRD while plan tasks remain: a decision reversed, a story that cannot be built as written, a spike's ADR that reshapes tasks. A new idea that does not block the sprint is not a replan: it goes to the brief's roadmap (`feature`, step 1).

## Steps

1. **Q&A** — The CTO asks the owner about the change only, in plain chat, until no decision is open. Done when no question is open.
2. **PRD, TRD and plan** — Dispatch `fabreak:product-manager` with the owner's answers verbatim (`agents/product-manager.md`, Replan): a dated Changes section in the PRD, the unchecked tasks rewritten, ticked ones kept, and a "Replan <date>" section listing each withdrawn task and its replacement. When the change touches the design, `fabreak:fullstack-engineer` updates the TRD's sprint design (an ADR for a reversed one-way door) and QA updates the test ideas. The CTO shows the owner the changed sections as an interview round. Done when the owner approved.
3. **Running engineers** — An engineer still working on a withdrawn task gets one question to the owner, finish or stop; a stopped one is ended with `TaskStop` and its branch left unmerged. Done when no engineer works on a withdrawn task.
4. **Commit and continue** — Record commit of the PRD, the TRD and the plan, then board.md, Dispatch, for the new tasks.

## Artifacts

The PRD and the plan with their change sections, the TRD's updated sprint design when the design changed.

## Stop asking when

The owner has approved the changed sections.

## Done when

The changed documents are committed, no engineer works on a withdrawn task, and the new tasks are dispatched or waiting.
