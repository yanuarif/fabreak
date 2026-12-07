---
name: feature
description: "fabreak entry: a change to a repo that has CONTEXT.md."
argument-hint: "[--grill] [request]"
disable-model-invocation: true
---

# feature

Entry `feature` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `feature` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

A change to a repo that has `CONTEXT.md` and no open plan for this change. Named without `CONTEXT.md`: one question first, whether `takeover` was meant.

## Steps

1. **Discovery** — The CTO reads `CONTEXT.md` and `docs/adr/` (when present) so the questions use the project's terms, then interviews the owner in plain chat until no decision is open: what changes, for whom, what stays, edge cases, out of scope. Each round asks every open question at once, numbered, with the CTO's recommended answer beside each. `--grill`: the CTO also challenges each answer (cost, risk, a simpler option) before accepting it. Done when no question is open.
2. **Approach** — Two or three approaches with a recommendation; the owner picks one. Done when one is picked.
3. **Design** — `design.md` when the feature has screens. Done when the owner approved the canvas, or no screens was said.
4. **Spec and domain** — Dispatch `fabreak:product-manager` with the owner's answers verbatim, the picked approach and the Screens from step 3. It writes `docs/superpowers/specs/<date>-<feature>-design.md`, and new terms and decisions into `CONTEXT.md` and `docs/adr/` (none when the spec introduces none). The CTO shows the owner the spec as an interview round; changes go back to the same agent. Commit on the default branch. Done when the owner approved and the commit exists.
5. **Plan** — The same Product Manager writes `docs/superpowers/plans/<date>-<feature>.md`; a task that builds or changes a screen names the canvas URL and its artboards. Commit it. Done when the plan is committed.
6. **Build** — board.md: the permission round, then dispatch; each task runs loop.md.

## Artifacts

The spec (with its Screens section and canvas when the feature has screens), the plan, and any new entries in `CONTEXT.md` and `docs/adr/`.

## Stop asking when

The spec is approved.

## Done when

The plan is committed on the default branch and every task is ticked or has a running or waiting engineer. Code is written only by an engineer.
