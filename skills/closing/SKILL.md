---
name: closing
description: "fabreak entry: handover to a client: e2e evidence, UAT sign-off by the client, access."
argument-hint: "[request]"
disable-model-invocation: true
---

# closing

Entry `closing` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `closing` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

Handover of a delivered product to a client: e2e evidence, the client's UAT sign-off, a closing note, access.

Two kinds of check, never mixed: an **e2e scenario** is run by the QA Engineer or a test runner, and its output is evidence; **UAT** (user acceptance testing) is done by the client or a real user, and its result is a sign-off. An e2e run is never reported as UAT.

## Steps

1. **Features** — The list of delivered features, from the accepted PRDs. The owner confirms it in one interview round. Done when the list is confirmed.
2. **Scenarios and scripts** — The permission round (board.md), then one `fabreak:qa-engineer` per feature, at most three at once, with `isolation: "worktree"` (it opens a PR or MR from the branch `closing-<feature>`), with the feature, its PRDs and their acceptance criteria, how to run the product, and the instruction to write the e2e scenario and the UAT script (`agents/qa-engineer.md`, Closing, steps 1 and 3), reusing the sprints' e2e tests. The CTO shows the owner every scenario and script as one interview round; changes go back to the same QA agent. Done when the owner approved them.
3. **e2e** — The same QA agents run their scenarios and save the evidence to `evidence/closing/<feature>/e2e/` (Closing, step 2 of their file). A failing scenario becomes a `fix`. Done when every scenario passes and its evidence is committed.
4. **UAT** — The CTO gives the owner the UAT scripts for the client and waits. The owner's report of the client's result goes to the same QA agent, which writes `evidence/closing/<feature>/uat.md` exactly as reported. A failed step becomes a `fix`. Done when the client signed off every feature.
5. **Merge** — Each QA branch through loop.md from step 2, with the code review alone. Done when every branch is merged.
6. **Closing note** — `fabreak:product-manager` writes `docs/closing-note.md`: what was delivered, what was deferred, how to run and deploy, and where the e2e evidence and the UAT sign-offs live. Commit it. Done when the commit exists.
7. **Access** — board.md, Owner steps: transfer or revoke repo, hosting, store and cloud access. Done when the owner reports each step done.

## Artifacts

`evidence/closing/<feature>/e2e/`, `uat-script.md` and `uat.md` per feature, `docs/closing-note.md`.

## Stop asking when

The owner has approved the e2e scenarios and the UAT scripts.

## Done when

Every feature has passing e2e evidence and the client's UAT sign-off on the default branch, the closing note is committed, and the owner reports access handled.
