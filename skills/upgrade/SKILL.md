---
name: upgrade
description: "fabreak entry: a dependency, runtime or platform version jump."
argument-hint: "[what to upgrade]"
disable-model-invocation: true
---

# upgrade

Entry `upgrade` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `upgrade` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

A dependency, runtime or platform version jump. One task per jump: a major, a minor with breaking changes, a toolchain, an SDK.

## Steps

1. **Breaking changes** — An engineer reads the upgrade's changelog or migration guide read-only (`agents/fullstack-engineer.md`, Other work) and lists every breaking change that touches this repo and every build target (each platform, each flavour). Done when the list is written.
2. **Upgrade** — The permission round (board.md), then one `fabreak:fullstack-engineer` with the list as its brief and this verification: the whole suite plus a build of every target, each summary line printed; a red test first for every behaviour change the upgrade introduced. A runtime or platform jump also updates the TRD's Deployment section, and supersedes the ADR that chose the old version when one exists. Then loop.md from step 2, with the list as the spec; the Security Engineer's audit runs on every target.
3. **Owner steps** — Store or console changes (a new minimum OS, an SDK requirement, a signing change): board.md, Owner steps. Done when the owner reports them done.

## Artifacts

The upgrade PR or MR, the per-target verification lines in its description.

## Stop asking when

The target list and the breaking-change list are written.

## Done when

Every target builds, the suite is green on every target, the PR or MR is merged, and the owner's console steps are reported done.
