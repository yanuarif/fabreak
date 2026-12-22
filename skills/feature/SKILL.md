---
name: feature
description: "fabreak entry: the next sprint of a product that has a brief."
argument-hint: "[--grill] [request]"
disable-model-invocation: true
---

# feature

Entry `feature` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `feature` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

A product that has `docs/fabreak/brief.md` and no open plan: the request is the next roadmap row, or new behaviour the owner asks for now (a refactor, an upgrade or docs only is `change`). With an open plan or a sprint under review, only step 1 runs: scope locks when the PRD is approved (`sprint.md`), so the request becomes a roadmap row for a later sprint and the running sprint goes on; a request that blocks the running sprint is `sprint.md`, Replan, instead. Named without a brief: one question first, whether `takeover` (code present) or `migrate` (a legacy layout) was meant.

## Steps

1. **Roadmap** — The request matches the next roadmap row: that row is this sprint (with a sprint running, the row is named to the owner in one line and nothing changes). A request the roadmap does not hold: save the owner's words to `docs/fabreak/inputs/<date>-<slug>.md`, run a short Q&A round on it (`sprint.md`, Brief, step 2), and propose the brief's change: a new row (or a split into several, each a vertical slice), placed in the order the owner picks, after the running sprint's row when one runs. The change goes into the brief's Changes section on the owner's approval; record commit. Done when the request's roadmap row exists and is approved.
2. **Sprint** — `sprint.md`: Planning, Build, Review and Retro for that row. A sprint whose design needs a one-way door Sprint 0 did not plan for gets its ADR and the owner's approval in Planning step 6.

## Artifacts

The input and the brief's Changes section when the roadmap changed, the sprint's PRD and plan, the sprint TRD and any new ADRs, the architecture TRD after the fold, the sprint's evidence and retro.

## Stop asking when

The roadmap row, the PRD and the sprint TRD are approved; then the sprint review. With a sprint running, the roadmap row is approved.

## Done when

The sprint's review is done and its retro committed; with a sprint running, step 1's Done when. Code is written only by engineers and QA.
