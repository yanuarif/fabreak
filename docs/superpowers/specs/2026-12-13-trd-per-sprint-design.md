# One TRD per sprint

Date: 2026-12-13. Version 0.15.0. Builds on `2026-12-07-brief-prd-trd-design.md`.

## Why

Since 0.11.0 a product had one living TRD, `docs/trd.md`, that grew a sprint section every sprint and kept them under History. The owner found it too long to read: a sprint's design should be its own short document beside its PRD, and the architecture should have its own document from Sprint 0.

## Decisions (owner, in conversation)

| # | Decision |
|---|---|
| 1 | Sprint 0's TRD is the **architecture TRD** and stays living: The actual design, the Decisions table in force, the product-wide security controls. At the retro, the sprint's architecture changes are folded into it. A sprint TRD is frozen once its sprint is accepted. An agent reads two TRDs: the architecture TRD and the running sprint's. |
| 2 | Files: `docs/trd/sprint-00-architecture.md`, and `docs/trd/sprint-<NN>-<slug>.md` with the slug of the sprint's PRD. |
| 3 | A sprint TRD holds only that sprint: the owner's summary, a link to its PRD, the sprint's drivers, the design (what changes, two-way and one-way doors, seams), its new decisions with their ADRs, its security (threat model and ids), and the Testing strategy for its PRD's test ideas. Abuse cases waiting for a PRD stay in the architecture TRD. |
| 4 | `/fabreak:migrate` splits a committed `docs/trd.md` (fabreak 0.11 to 0.14): the main part becomes the architecture TRD, each `Sprint <NN> design` section, open or in History, its own sprint TRD. The router sends a repository with `docs/trd.md` there. |

## Decided without a question

- Security ids carry their sprint: `S0.1` in the architecture TRD, `S3.2` in Sprint 03's TRD, so a `Covers:` line can name a product-wide control and a sprint's own control without a clash. At the fold, a sprint control that guards the product from then on is copied into the architecture TRD's Security table under the same id. Ids from before 0.15 keep their names.
- A sprint TRD has a Status line like its PRD: `draft | approved <date> | accepted <date>`.
- The architecture TRD lists every sprint TRD in a **Sprint TRDs** table with the date each was folded; its History keeps only superseded decisions.
- A task of the running plan whose diff changes the architecture updates the sprint TRD's design in the same pull request; work that is not a plan task (a `fix`, a `change`, a spike) updates the architecture TRD directly, even while a plan is open. The spec check reads it that way.
- The router reads the brief and the TRDs from the default branch, so a task worktree cut before a migration is not sent back to `migrate`.
- A spike's ADR gets its row in the architecture TRD's Decisions table.
- The split in `migrate` is a move, not a rewrite: the CTO does it with `git mv` and edits, in one record commit, and names the files to the owner without an approval round.
- The router's "Brief, no TRD" row looks for the architecture TRD.
- `takeover` writes its retroactive TRD as the architecture TRD.
- A new fixture, `single-trd`, keeps the 0.11 to 0.14 layout for dry-running `migrate`; `greenfield-with-plan` moves to the new layout.

## Not covered

- Untested until a live run: the fold on a real sprint, and `migrate` splitting a long `docs/trd.md`.
