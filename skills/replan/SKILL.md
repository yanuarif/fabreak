---
name: replan
description: "fabreak entry: the spec changed while plan tasks remain."
argument-hint: "[what changed]"
disable-model-invocation: true
---

# replan

Entry `replan` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `replan` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

The spec changed while plan tasks remain: a decision reversed, a scope cut, a spike's ADR that reshapes tasks.

## Steps

1. **Discovery** — The CTO interviews the owner on the change only, in plain chat, until no decision is open. Done when no question is open.
2. **Spec and plan** — Dispatch `fabreak:product-manager` with the owner's answers verbatim (`agents/product-manager.md`, Replan): the spec updated in place with a dated "Changes" section; the unchecked tasks rewritten, ticked ones kept, and a "Replan <date>" section listing each withdrawn task and its replacement. The CTO shows the owner the changed spec sections as an interview round. Done when the owner approved.
3. **Running engineers** — An engineer still working on a withdrawn task gets one question to the owner, finish or stop; a stopped one is ended with `TaskStop` and its branch left unmerged. Done when no engineer works on a withdrawn task.
4. **Commit and continue** — Commit the spec and the plan on the default branch, then board.md, Dispatch, for the new tasks.

## Artifacts

The updated spec and plan, each with its change section.

## Stop asking when

The owner has approved the updated spec sections.

## Done when

Spec and plan are committed with their change sections, no engineer works on a withdrawn task, and the new tasks are dispatched or waiting.
