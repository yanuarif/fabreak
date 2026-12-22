# Documents

Keep project records under `docs/fabreak/`. Paths in the templates start at the repository root unless they are relative Markdown links.

The owner reads three documents: the **brief**, the current **PRD** and the current **sprint TRD** (the **architecture TRD** at Sprint 0, and the parts of it that change). Everything else is for the agents (the plan, shown on the plan board) or for reference (the ADRs). Each document has one owner who writes it; the CTO commits it as a record commit (board.md).

| File | Written by | How many | Lifetime |
|---|---|---|---|
| `docs/fabreak/inputs/<date>-<slug>.md` | the owner, saved verbatim by the CTO | one per request that starts a brief or changes it | never edited |
| `docs/fabreak/brief.md` | CTO | one per product (repository) | living, with a Changes section |
| `docs/fabreak/prd/sprint-<NN>-<slug>.md` | Product Manager; Test ideas by QA | one per sprint | frozen when the sprint's review ends, except its Status line |
| `docs/fabreak/trd/sprint-00-architecture.md` | Fullstack Engineer; Security by the Security Engineer; QA moves abuse cases out of it | one per product, from Sprint 0 | living; each sprint's architecture changes are folded in at its retro |
| `docs/fabreak/trd/sprint-<NN>-<slug>.md` | Fullstack Engineer; Security by the Security Engineer; Testing strategy by QA | one per sprint, the slug of its PRD | frozen when the sprint is accepted, except its Status line |
| `docs/fabreak/adr/NNNN-<slug>.md` | whoever writes the TRD decision | one per one-way-door decision | never edited, only its Status line |
| `docs/fabreak/plans/sprint-<NN>-<slug>.md` | Product Manager | one per sprint | ticked by the CTO |
| `docs/fabreak/design-system.md` | UI/UX Designer | one per product using written design | updated with the design |
| `docs/fabreak/research/` | Fullstack Engineer | code maps and spike findings | kept for reference |
| `docs/fabreak/triage.md` | CTO | one per repository | one line per decision |

Every document opens with a summary of at most five lines. The brief and a PRD fit about two pages above their appendices. Plain words; a term from the brief's Terms is used exactly as defined there.

## Input

The owner's own words, saved exactly as sent, character for character. The CTO offers this template and accepts any part of it:

```
Idea or problem:
For whom:
Why now:
Expected result:
Constraints (deadline, budget, platform, regulation, who maintains it after handover):
Notes:
```

## Brief

```markdown
# <Product> Brief

> Summary: <at most five lines>

## Problem and opportunity
## Users
## Goals and success metrics        <each metric with a number and a date>
## Scope and non-goals
## Constraints                      <deadline, budget, platforms, regulation, data location, who maintains it>
## Assumptions and risks            <each with how and when it gets validated>
## Stack                            <template (stack, URL, cloned commit) or none; profile (name, lines adopted) or none; ADR 0001; `Design: <tool> · design system <reference>` for a product with a UI>
## Roadmap
| Sprint | Goal (one sentence) | Vertical slice | PRD |
|---|---|---|---|
| 1 | ... | ... | docs/fabreak/prd/sprint-01-<slug>.md |
## Changes                          <dated: what changed, why, the owner's approval date>

## Decision log                     <appendix: each Q&A answer of the owner, verbatim, by round and number>
## Terms                            <appendix: | Term | Meaning in this product | Avoid |>
```

## PRD

```markdown
# Sprint <NN>: <title>

> Summary: <at most five lines>
Brief: docs/fabreak/brief.md · Roadmap row: <n> · Status: draft | approved <date> | accepted <date>

## Description                      <what it is>
## Problem                          <what problem it solves>
## Why                              <how we know the problem is real and worth solving now>
## Success                          <how we will know it is solved: measurable>
## Audience                         <who this sprint is for>
## User stories
### US1: <title>
As a <user>, I want <action>, so that <benefit>.
Acceptance criteria:
- AC1.1 <observable, testable statement>
## What                             <flows as numbered steps; Screens: the design reference, one line per artboard, approval date (both by the designer when the sprint has screens)>
## Scope                            <in, and explicitly out>
## Test ideas                       <QA; abuse cases from the Security Engineer>
| Id | Story | Idea | Kind (normal, edge, negative, abuse) |
|---|---|---|---|
| T1 | US1 | ... | edge |
## Changes                          <only while the sprint runs: dated, through a replan (sprint.md)>
```

## Architecture TRD

`docs/fabreak/trd/sprint-00-architecture.md`: the system as it is today. Written in Sprint 0 (or by `takeover` and `migrate`), changed at each retro's fold and by work that is not a task of the running plan (a `fix`, a `change`, a spike).

```markdown
# <Product> architecture TRD

> Summary for the owner: <at most five lines: the system, the decisions in force, what changed last>

## Context and scope                <short background; links the brief>
## Goals and non-goals              <including quality targets: | Driver | Target | How it is proven |>
## The actual design                <the system design, always as the system is today>
### System context                  <the product as one box, its users, external systems; a Mermaid diagram>
### Containers                      <web, API, database, workers, storage, and who talks to whom>
### Data model                      <core entities and relations>
### Critical flows                  <two or three sequence diagrams for the riskiest flows>
### APIs and integrations           <key contracts; what happens when an external system is down>
### Deployment                      <environments, how to release, how to roll back>
### Seams                         <the module interfaces the tests go through; two-way doors decided in Sprint 0>
## Fragile parts                   <takeover and migrate only: parts of today's code that break easily, each with why>
## Decisions                        <only decisions in force>
| # | Decision | Short reason | Detail |
|---|---|---|---|
| 1 | ... | ... | [ADR 0001](../adr/0001-stack.md) |
## Cross-cutting concerns
### Security                       <Security Engineer: trust boundaries, threats, product-wide controls; a list "Abuse cases for the next PRD" until QA moves them into one>
| Id | Must be tested | Proven by (automated test, PR review, manual before release) |
|---|---|---|
| S0.1 | ... | automated test |
### Observability                  <logs, metrics, alerts>
## Sprint TRDs
| Sprint | TRD | Folded |
|---|---|---|
| 01 | [sprint-01-<slug>](sprint-01-<slug>.md) | <date, or `not yet` while the sprint runs> |
## History                          <superseded decisions, newest first>
```

## Sprint TRD

`docs/fabreak/trd/sprint-<NN>-<slug>.md`, beside the PRD of the same name: how this sprint changes the system. Only what the sprint adds or changes; the rest is in the architecture TRD.

```markdown
# Sprint <NN> TRD: <title>

> Summary for the owner: <at most five lines: what changes, each new decision with its cost, risk and how hard it is to reverse>
PRD: docs/fabreak/prd/sprint-<NN>-<slug>.md · Architecture: docs/fabreak/trd/sprint-00-architecture.md · Status: draft | approved <date> | accepted <date>

## Drivers                          <the quality targets this sprint adds or tightens: | Driver | Target | How it is proven |>
## Design                           <what changes in the system and why; Mermaid for a changed flow or data model>
### Doors                          <two-way doors decided here; one-way doors, each with its ADR>
### Seams                          <the module interfaces the tests go through; the plan's Seam: lines come from here>
## New decisions                    <only one-way doors, each with its ADR>
| Decision | Short reason | Detail |
|---|---|---|
| ... | ... | [ADR NNNN](../adr/NNNN-<slug>.md) |
## Security                         <Security Engineer: what this design changes in trust boundaries and threats; what must be tested>
| Id | Must be tested | Proven by (automated test, PR review, manual before release) |
|---|---|---|
| S<N>.1 | ... | automated test |
## Testing strategy                 <QA: | Test idea | Level (unit, integration, e2e, exploratory) | Seam or file |>
```

Rules:
- A security id carries its sprint number without the leading zero: `S0.1` in the architecture TRD, `S3.2` in Sprint 03's TRD. Ids written before fabreak 0.15 (`S1`) keep their names.
- A task of the running plan whose pull request changes the architecture updates the sprint TRD's Design, with an ADR and a New decisions row for a one-way door. Work that is not a task of the running plan (a `fix`, a `change`, a spike), even while a plan is open, updates the architecture TRD's The actual design and Decisions table directly.
- The engineer who writes a sprint TRD adds its row to the architecture TRD's Sprint TRDs with `not yet`; the fold fills in the date.
- The fold, at the retro: the sprint's Drivers go into Goals and non-goals, its Design and Seams into The actual design, its New decisions into the Decisions table (a row already there, such as a spike's, is not added twice), each of its security controls that guards the product from then on into the architecture TRD's Security table under the same id; the Sprint TRDs row gets the date; the summary's "what changed last" names this sprint. At the retro's commit the sprint TRD's Status becomes `accepted <date>` (`sprint.md`, Retro), and it is not edited again.
- A decision is entered in the Decisions table only with its ADR; a superseded decision leaves the table, its ADR gets `Status: Superseded by NNNN`, and the row moves to History.

## ADR

```markdown
# NNNN. <Decision>

Status: Accepted <date> | Superseded by NNNN
Sprint: <NN>

## Context                          <the situation and the drivers at the time>
## Decision
## Alternatives                     <each with why it lost>
## Consequences                     <what becomes easier, what becomes harder, how to reverse it>
```

Only one-way doors get an ADR: a choice with real alternatives that is expensive to reverse or crosses modules (the datastore, the auth model, multi-tenancy, the cloud, a public API's style). Two-way doors are written in the sprint TRD. A decision already visible in old code is written with `Status: Accepted (retroactive)`.

## Plan

```markdown
# Sprint <NN> Plan

**Goal:** <the sprint goal from the roadmap>
**PRD:** docs/fabreak/prd/sprint-<NN>-<slug>.md · **TRD:** docs/fabreak/trd/sprint-<NN>-<slug>.md

### Task 1: <short title>

Depends on: none
Files: <every file this task creates or changes>
Seam: <the function or endpoint the tests go through, and the test file>
Covers: <story ids, test idea ids, security ids: US1, T1, T3, S3.2, S0.1>
Agent: qa-engineer                <only on QA's e2e task; every other task goes to the Fullstack Engineer>
Canvas: <the design reference and artboard names, only for a task with a screen>

- [ ] **Step 1: Failing test: <behaviour>**
- [ ] **Step 2: Minimal implementation**
- [ ] **Step 3: Commit**
```

Rules: one task is one pull request a reviewer reads in one sitting; tasks that touch the same file depend on each other; every acceptance criterion, every test idea at the unit or integration level and every security id proven by an automated test is covered by some task; e2e test ideas go to QA's own task at the end of the plan. The plan board reads `### Task N:` headings and `- [ ]` steps, so the format stays exact.
