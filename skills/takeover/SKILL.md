---
name: takeover
description: "fabreak entry: first contact with code that has no domain model."
argument-hint: "[request]"
disable-model-invocation: true
---

# takeover

Entry `takeover` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `takeover` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

First contact with code that has no domain model: no `CONTEXT.md`, source files present. The repo stays on the owner's hosting; hosting.md detects it.

## Steps

1. **Code map** — Dispatch `fabreak:fullstack-engineer` without a worktree, read-only, with the question "What does this codebase do, and how is it built, tested and run?" The code is the primary source: entry points, modules, build and test commands, external services, the deep modules, the seams and where tests belong. It writes `docs/research/<date>-codebase-map.md` and changes nothing else. Done when the map exists.
2. **Domain model** — Dispatch `fabreak:product-manager` with the map: the glossary into `CONTEXT.md` with a "Seams" section from the map; decisions already visible in the code become ADRs in `docs/adr/`, marked retroactive. Commit on the default branch. Done when the commit exists.
3. **Bootstrap** — The `bootstrap` entry: `CLAUDE.md`, the CI question, pre-commit and the owner steps.
4. **Characterization tests** — One question: "One task per module; the modules are <list from the map's seams>. Confirm?" Then the permission round and one engineer per module (board.md), each writing tests at its seams that lock today's behaviour, without changing source files. Spec for the spec check: "behaviour unchanged: the tests describe what the code does today". Wait until the suite is green on the default branch (state check 2; a local run counts when there is no remote). Done when every module's task has merged.
5. **The change itself** — The `feature` entry from its step 1, one plan per change.

## Artifacts

`docs/research/`, `CONTEXT.md`, `docs/adr/`, `CLAUDE.md`, the characterization suite, the first change plan.

## Stop asking when

The owner has confirmed the module list, and later the change's spec is approved.

## Done when

`CONTEXT.md`, `CLAUDE.md`, `docs/research/` and `docs/adr/` exist, the characterization suite is green on the default branch, and the first change plan is committed.
