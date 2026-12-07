---
name: docs-only
description: "fabreak entry: documentation changes only."
argument-hint: "[request]"
disable-model-invocation: true
---

# docs-only

Entry `docs-only` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `docs-only` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

Documentation changes only: README, guides, ADR text, a rendered docs site. Source and test files stay untouched.

## Steps

1. **Pages** — Which pages change and why, one line each. Done when the list is written.
2. **Look** — A rendered docs site whose layout or design changes: `fabreak:ui-ux-designer` writes the visual direction. Done when the note exists, or the layout stays.
3. **Write** — The permission round (board.md), then `fabreak:product-manager` with `isolation: "worktree"` writes the pages (`agents/product-manager.md`, Other work); a docs site whose code or build changes goes to a `fabreak:fullstack-engineer` instead, with the page list and the visual direction. Either one opens the PR or MR after the docs lint, the site build or a preview, summary line printed. Done when the result carries the PR or MR URL.
4. **Review and merge** — loop.md from step 2, with the code review alone and no dependency audit.

## Artifacts

The changed pages, the PR or MR.

## Stop asking when

The page list is written.

## Done when

The lint or build is green, the code review has no load-bearing finding, and the PR or MR is merged.
