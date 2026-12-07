# Documents

The owner reads three documents: the **brief**, the current **PRD** and the **TRD**. Everything else is for the agents (the plan, shown on the plan board) or for reference (the ADRs). Each document has one owner who writes it; the CTO commits it as a record commit (board.md).

| File | Written by | How many | Lifetime |
|---|---|---|---|
| `docs/inputs/<date>-<slug>.md` | the owner, saved verbatim by the CTO | one per request that starts a brief or changes it | never edited |
| `docs/brief.md` | CTO | one per product (repository) | living, with a Changes section |
| `docs/prd/sprint-<NN>-<slug>.md` | Product Manager; Test ideas by QA | one per sprint | frozen when the sprint's review ends, except its Status line |
| `docs/trd.md` | Fullstack Engineer; Security by the Security Engineer; Testing strategy by QA | one per product | living; sprint sections move to History at the retro |
| `docs/adr/NNNN-<slug>.md` | whoever writes the TRD decision | one per one-way-door decision | never edited, only its Status line |
| `docs/plans/sprint-<NN>-<slug>.md` | Product Manager | one per sprint | ticked by the CTO |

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
| 1 | ... | ... | docs/prd/sprint-01-<slug>.md |
## Changes                          <dated: what changed, why, the owner's approval date>

## Decision log                     <appendix: each Q&A answer of the owner, verbatim, by round and number>
## Terms                            <appendix: | Term | Meaning in this product | Avoid |>
```

## PRD

```markdown
# Sprint <NN>: <title>

> Summary: <at most five lines>
Brief: docs/brief.md · Roadmap row: <n> · Status: draft | approved <date> | accepted <date>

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

## TRD

```markdown
# <Product> TRD

> Summary for the owner: <at most five lines: what changed in this sprint, new decisions>

## Context and scope                <short background; links the brief>
## Goals and non-goals              <including quality targets: | Driver | Target | How it is proven |>
## The actual design                <the system design, always as the system is today>
### System context                  <the product as one box, its users, external systems; a Mermaid diagram>
### Containers                      <web, API, database, workers, storage, and who talks to whom>
### Data model                      <core entities and relations>
### Critical flows                  <two or three sequence diagrams for the riskiest flows>
### APIs and integrations           <key contracts; what happens when an external system is down>
### Deployment                      <environments, how to release, how to roll back>
## Decisions                        <only decisions in force>
| # | Decision | Short reason | Detail |
|---|---|---|---|
| 1 | ... | ... | [ADR 0001](adr/0001-stack.md) |
## Cross-cutting concerns
### Security                       <Security Engineer: trust boundaries, threats, controls; what must be tested>
| Id | Must be tested | Proven by (automated test, PR review, manual before release) |
|---|---|---|
| S1 | ... | automated test |
### Observability                  <logs, metrics, alerts>
## Testing strategy                 <QA: | Test idea | Level (unit, integration, e2e, exploratory) | Seam or file |>
## Sprint <NN> design               <how this sprint changes the system; seams for the plan>
## History                          <earlier sprint designs and superseded decisions, newest first>
```

Rules: The actual design is updated in the same pull request that changes the architecture. At the retro, the sprint's design is folded into The actual design and the section moves to History. A decision is entered in the Decisions table only with its ADR; a superseded decision leaves the table, its ADR gets `Status: Superseded by NNNN`, and the row moves to History.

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

Only one-way doors get an ADR: a choice with real alternatives that is expensive to reverse or crosses modules (the datastore, the auth model, multi-tenancy, the cloud, a public API's style). Two-way doors are written in the sprint's design. A decision already visible in old code is written with `Status: Accepted (retroactive)`.

## Plan

```markdown
# Sprint <NN> Plan

**Goal:** <the sprint goal from the roadmap>
**PRD:** docs/prd/sprint-<NN>-<slug>.md · **TRD:** docs/trd.md, Sprint <NN> design

### Task 1: <short title>

Depends on: none
Files: <every file this task creates or changes>
Seam: <the function or endpoint the tests go through, and the test file>
Covers: <story ids, test idea ids, security ids: US1, T1, T3, S2>
Agent: qa-engineer                <only on QA's e2e task; every other task goes to the Fullstack Engineer>
Canvas: <the design reference and artboard names, only for a task with a screen>

- [ ] **Step 1: Failing test: <behaviour>**
- [ ] **Step 2: Minimal implementation**
- [ ] **Step 3: Commit**
```

Rules: one task is one pull request a reviewer reads in one sitting; tasks that touch the same file depend on each other; every acceptance criterion, every test idea at the unit or integration level and every security id proven by an automated test is covered by some task; e2e test ideas go to QA's own task at the end of the plan. The plan board reads `### Task N:` headings and `- [ ]` steps, so the format stays exact.
