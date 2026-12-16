# Manual Handoff Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans or superpowers:subagent-driven-development. Steps use checkboxes for tracking.

**Goal** — Resume one interrupted task in either local client without a final export.

**Architecture** — One Git-aware Python helper stores and validates JSON records. One protocol drives the Claude and Codex adapters, with the host and approval checks performed by the CTO.

**Tech Stack** — Python 3.9+ standard library, Git, Markdown skills, unittest.

**Spec** — [Approved manual handoff design](../specs/2026-12-16-manual-handoff-design.md)

## Global constraints

- One clone, manual invocation, one active writer per item. Preserve plan and board formats.
- No service, automatic switch, credential copying or permission inheritance.
- Read-only discovery before ordinary routing. Validate host state before repeating an external action.

## Review focus

- Worktree paths with spaces and partial edits survive takeover.
- A racing claim or interrupted write preserves the winning revision.
- Same task number in another plan stays independent.
- Malformed, redirected or outdated data fails closed.
- A missing worktree after confirmed merge allows recording only.

### Task 1: Local checkpoint helper

**Files** — Create `scripts/handoff.py` and `tests/test_handoff.py`.

**Interface** — From a checkout, use `list`, `show ID`, `start PROVIDER`, `claim ID REV PROVIDER`, `save ID REV TOKEN` and `finish ID REV TOKEN`. Use JSON stdin for start and save. Return JSON, nonzero on error.

- [x] Test both directions in fixture clones, dirty state, legacy hints, plan identity, stale tokens, concurrent claims, interrupted replacement, corrupt data, worktree mismatch, merge recovery and lifecycle. Assert identical Git status before and after discovery, and exactly one winning claim.
- [x] Run `python3 -m unittest discover -s tests -p test_handoff.py` and observe missing helper.
- [x] Implement versioned schema, Git inspection, guarded atomic mutations and recovery hints.
- [x] Run the same tests and verify all pass.
- [x] Commit the helper and tests.

### Task 2: Both clients and release checks

**Files** — Create `skills/resume/SKILL.md`, `skills/fabreak/handoff.md` and `codex/fabreak/SKILL.md`. Update router, board, loop, roles, fix and change entries, README, CONTRIBUTING, manifests, dry runs and check workflow.

**Interface** — Both clients use Task 1's commands. The Claude entry and Codex skill load the same protocol and preserve role separation.

- [x] Test the two entry points, portable resource resolution, lifecycle instructions and terminal stops. Verify the tests fail before adding the adapters.
- [x] Connect dispatch, worker and review instructions. Document install, use and removal, and add CI coverage.
- [x] Run fixture dry runs and the CONTRIBUTING checks. Record simulated and live results separately.
- [x] Commit integration, documentation and checks.

## Verification record

See [dry runs](../../dry-runs.md) for the separate simulated and live results. The live Codex test continued a seeded Claude checkpoint. Claude Code's usage limit blocked the return trial before claim. Repeat that trial before evaluating automatic switching or concurrent pairing.
