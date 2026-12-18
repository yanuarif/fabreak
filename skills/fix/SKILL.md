---
name: fix
description: "fabreak entry: a bug report."
argument-hint: "[--release] [bug report]"
disable-model-invocation: true
---

# fix

Entry `fix` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `fix` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

A bug report, in a repo with or without an open plan. The bug report is the spec. `--release`: the fix lands on the release branch first, then backports to the default branch.

## Steps

1. **Brief** — Write the bug report: symptom, expected behaviour, steps to reproduce, environment, the error text verbatim, and the seam the regression test goes through (function and test file); find the seam in the code when the report has none. Done when every field is filled.
2. **Dispatch** — Follow `handoff.md` through completion with the sanitized report, seam and expected behaviour. The permission round (board.md), then one `fabreak:fullstack-engineer` (board.md, Dispatch) with the bug report as its brief and this instruction: reproduce it with the report's steps; find the root cause (`skills/fabreak/roles/fullstack-engineer.md`, step 4); write the regression test at the seam and show it red; make the smallest fix that turns it green; verify; open the PR or MR naming the root cause. `--release`: the branch is cut from the release branch, which the dispatch names. Done when the engineer's result is `done`.
3. **Review and merge** — loop.md from step 2, with the bug report as the spec for the spec check.
4. `--release` only: use the linked backport stage in `handoff.md`, Recording. At a single-item stop report the stage and wait. Otherwise a second engineer cherry-picks the fix onto the default branch in its own PR or MR, then loop.md from step 2.

## Artifacts

The regression test, the fix, the PR or MR naming the root cause.

## Stop asking when

The bug reproduces. Two cases come back from the engineer as `needs-owner`: the report's steps do not reproduce it (what differs in the owner's environment), or the code's arithmetic and the report's expected value disagree (where the expected value comes from).

## Done when

The regression test is green, the suite is green, and the PR or MR is merged. With `--release`, both branches carry the fix.
