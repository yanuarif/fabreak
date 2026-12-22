# Brief, PRD, TRD and sprints

Date: 2026-12-07. Version 0.11.0. Builds on `2026-12-07-agent-team-design.md`.

## Why

0.10.0 gave fabreak a team of agents, but the documents they wrote still followed the old model: one spec per change mixing product and technical content, `CONTEXT.md`, a folder of ADRs, plans under `docs/superpowers/`. The owner wants a human team to read as few documents as possible, each written by the role that owns it, and a clear rhythm of work for a team whose builders are agents.

## Decisions (owner, in conversation)

| Topic | Decision |
|---|---|
| Documents | Brief → PRD → TRD → plan. The PRD and the TRD are separate because different roles write them. |
| Brief | Written by the CTO from a Q&A with the owner. One brief per product, living. It can produce several PRDs. |
| PRD | Written by the Product Manager. One PRD per sprint. User stories with acceptance criteria live in the PRD. |
| TRD | Written by the Fullstack Engineer. One TRD per product, living. Its section **The actual design** is the system design. Final decisions sit in its Decisions table. |
| ADR | Kept as the reference document: the full reasoning behind a decision, never edited, superseded by a new ADR. The TRD's Decisions table lists the decisions in force with a link to each ADR. |
| Glossary | A **Terms** section at the end of the brief. `CONTEXT.md` goes away. |
| What the owner reads | The brief, the PRD and the TRD. The plan is shown on the plan board. |
| Sprint | Not a time box. One sprint = one PRD, from approval to the owner accepting a usable increment. Sized by what the owner can review in one sitting. Scope locks when the PRD is approved. |
| Sprint 0 | New products start with a foundation sprint: stack choice, the first TRD, bootstrap. |
| Stack | The CTO recommends from the brief's constraints, the owner's templates and stack profiles, the product's shape and how well agents work in it; the owner picks. Recorded in ADR 0001 and the TRD. |
| Architecture | The engineer derives measurable drivers, starts from the simplest default, departs only when a driver requires it, and treats one-way doors (ADR, owner approval) apart from two-way doors (engineer decides). |
| QA | In every sprint: test ideas on the PRD draft, test levels on the TRD draft, e2e and exploratory testing at the sprint review. UAT at closing as before. |
| Security | Threat model on the TRD draft (system level in Sprint 0, the sprint's delta after), abuse cases into the test ideas, and the list of what must be tested; then the per-PR review as before. |
| Folders | `docs/brief.md`, `docs/inputs/`, `docs/prd/`, `docs/trd.md`, `docs/adr/`, `docs/plans/`, `docs/triage.md`. No fallback to `docs/superpowers/`; `/fabreak:migrate` moves an existing repository over. |

## Decided without a question

- Templates for every document live in one file, `skills/fabreak/documents.md`; agents point at its sections.
- The sprint lifecycle (planning, build, review, retro) lives in `skills/fabreak/sprint.md`. `new` runs Sprint 0 then Sprint 1; `feature` runs the next sprint.
- Plans are named `sprint-<NN>-<slug>.md` so the plan board's newest-name rule picks the current sprint.
- The router detects a product by `docs/brief.md` instead of `CONTEXT.md`.
- Each plan task carries `Covers:` with the test idea and security ids it must satisfy; the CTO's spec check verifies them.
- The release decision moves to the sprint review: release now, or bundle with the next sprint.
- `/fabreak:migrate` moves plans, specs (marked legacy), the triage log, folds `CONTEXT.md` into the brief's Terms and the ADRs into the TRD's Decisions table, writing a retroactive brief and TRD for the owner to approve when they do not exist.
- This repository's own history stays in `docs/superpowers/`: it is fabreak's development record, not a product fabreak manages.

## Not covered

- Untested until a live run: the brief Q&A, Sprint 0, QA's two passes, the threat model, and `/fabreak:migrate` on a real repository.
