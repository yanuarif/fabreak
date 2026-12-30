---
name: change
description: "fabreak entry: one change without a plan: a refactor, a dependency or platform upgrade, or documentation only."
argument-hint: "[refactor | upgrade | docs] [request]"
disable-model-invocation: true
---

# change

Entry `change` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `change` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

One change that needs no plan, of one of three kinds. The first word of the request names the kind; otherwise the CTO reads it from the request, and asks one question when two kinds fit.

| Kind | The change | Its spec for the spec check |
|---|---|---|
| refactor | structure changes, behaviour stays | "`tests/` unchanged and green", where `tests/` means the repo's test directory, whatever its name |
| upgrade | a dependency, runtime, toolchain or SDK version jump; one task per jump | the breaking-change list |
| docs | README, guides, ADR text, a rendered docs site; source and test files untouched | the page list |

A bug is `fix`; a new behaviour is `feature`.

Use `handoff.md` from each implementation dispatch through the last owner step. Save the kind, brief and its checks. For characterization use the linked stage rule in Recording to preserve the intended refactor. At a single-item stop report the next stage and wait.

## Steps

1. **Brief** — By kind. Done when the brief is written.
   - refactor: the module, its interface today, the seam, and what the refactor improves (a smaller interface, fewer callers reaching inside, logic moved behind one seam); all four written. One question when the module has more than one candidate seam.
   - upgrade: the target list (each platform, each flavour), confirmed by the owner in one question; then an engineer reads the changelog or migration guide read-only (`skills/fabreak/roles/fullstack-engineer.md`, Code map or lookup) and lists every breaking change that touches this repo and each target.
   - docs: which pages change and why, one line each. A rendered docs site whose layout changes: `fabreak:ui-ux-designer` writes the visual direction (`skills/fabreak/roles/ui-ux-designer.md`, Docs sites).
2. **Safety net** — refactor only: tests at the seam pass (router state check 2 for this module). Without them, a characterization task first: the permission round (board.md), then an engineer writes tests at the seam that lock today's behaviour, merged through loop.md before the refactor starts. Done when the seam's tests are green on the default branch.
3. **Dispatch** — The permission round (board.md) unless step 2 ran it, then one agent (board.md, Dispatch, with the brief as its task):
   - refactor: `fabreak:fullstack-engineer`, with this rule: edit source files only, never test files; the PR or MR names the module's new interface.
   - upgrade: `fabreak:fullstack-engineer`, with this verification: the whole suite, the full e2e suite included, plus a build of every target, each summary line printed; a red test first for every behaviour change the upgrade introduced. A runtime or platform jump also updates the architecture TRD's Deployment section and supersedes the ADR that chose the old version, when one exists.
   - docs: `fabreak:product-manager` with `isolation: "worktree"` writes the pages (`skills/fabreak/roles/product-manager.md`, Docs pages); a docs site whose code or build changes goes to `fabreak:fullstack-engineer` instead, with the page list and the visual direction. Either one opens the PR or MR after the docs lint, the site build or a preview, summary line printed.
   Done when the result carries the PR or MR URL.
4. **Review and merge** — loop.md from step 2, with the kind's spec. refactor: the spec check is that `git diff <merge-base> <branch> --stat -- <test directory>` is empty and the suite is green. upgrade: the Security Engineer's audit runs on every target. docs: the code review and the spec check (only the listed pages changed, no source or test file), no security review or audit.
5. **Owner steps** — upgrade only: store or console changes (a new minimum OS, an SDK requirement, a signing change), board.md, Owner steps. Done when the owner reports them done.

## Artifacts

The PR or MR; for an upgrade, the per-target verification lines in its description.

## Stop asking when

The brief is written: the seam agreed; the target list confirmed and the breaking-change list written; or the page list written.

## Done when

The PR or MR is merged with its kind's spec holding (test files unchanged and the suite green; every target building and green, and the owner's console steps reported done; the lint or build green), and the code review has no load-bearing finding.
