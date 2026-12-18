---
name: new
description: "fabreak entry: an empty or nearly empty repo; a product shaped from scratch."
argument-hint: "[--grill] [product idea]"
disable-model-invocation: true
---

# new

Entry `new` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `new` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

An empty or nearly empty repo; a product shaped from scratch. State: no `docs/fabreak/brief.md`, no source files.

## Steps

1. **Brief** — `sprint.md`, Brief: the owner's input saved verbatim, the Q&A rounds, the brief with its roadmap, Decision log and Terms, the owner's approval. Ask about who maintains the product after handover and any platform or infrastructure the client mandates: Sprint 0 needs both. Done when the brief is approved and committed.
2. **Sprint 0** — `sprint.md`, Sprint 0: the stack, the template, the architecture TRD with ADR `0001-stack` and the system-level threat model, the owner's approval, then `bootstrap`. A resumed run whose `git log` has a `Start from the` commit, or whose brief's Stack section is filled, skips the stack question. After a template copy the repository has source files and a brief, which the router reads as a product: a later session resumes with `/fabreak:new`. Done when bootstrap is done.
3. **Portfolio** — Add this repository to `~/.claude/fabreak/repos.md` with the commands in `bootstrap` step 6, for every repo of the product. Done when `repos.md` lists the repository.
4. **Sprint 1** — `sprint.md`: Planning, Build, Review and Retro for the roadmap's first row.

## Artifacts

`docs/fabreak/inputs/`, `docs/fabreak/brief.md`, the template commit when one was picked, `docs/fabreak/trd/sprint-00-architecture.md`, `docs/fabreak/adr/0001-stack.md`, bootstrap's files, Sprint 1's PRD, TRD and plan, and the repository's line in `~/.claude/fabreak/repos.md`.

## Stop asking when

The brief is approved, the stack is picked and the architecture TRD is approved; then each sprint's own approvals.

## Done when

Sprint 1's review is done and its retro committed. Code is written only by engineers and QA.
