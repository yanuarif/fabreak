---
name: refactor
description: "fabreak entry: structure changes, behaviour stays."
argument-hint: "[module or request]"
disable-model-invocation: true
---

# refactor

Entry `refactor` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `refactor` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

Structure changes, behaviour stays. The spec is "`tests/` unchanged and green", where `tests/` means the repo's test directory, whatever its name.

## Steps

1. **Design** — The CTO names the module, its interface today, the seam, and what the refactor improves (a smaller interface, fewer callers reaching inside, logic moved behind one seam). That text is the engineer's brief. Done when the brief has all four.
2. **Safety net** — Tests at that seam pass (state check 2 for this module). Without them, a characterization task first: an engineer writes tests at the seam that lock today's behaviour, merged through loop.md before the refactor starts. Done when the seam's tests are green on the default branch.
3. **Refactor** — The permission round (board.md), then one `fabreak:fullstack-engineer` with the brief and this rule: edit source files only, never test files; the PR or MR names the module's new interface. Then loop.md from step 2; the spec check is that `git diff <merge-base> <branch> --stat -- <test directory>` is empty and the suite is green.

## Artifacts

The refactored module, the PR or MR.

## Stop asking when

The seam is agreed: one question when the module has more than one candidate seam.

## Done when

Test files are unchanged, the suite is green, and the PR or MR is merged.
