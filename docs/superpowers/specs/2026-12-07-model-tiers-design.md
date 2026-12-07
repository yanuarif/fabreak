# Model and effort per job

Date: 2026-12-07. Version 0.13.0. Builds on `2026-12-07-design-tools-design.md`.

## Why

Through 0.12.0 every agent inherited the CTO's model. Only two rules lowered it: an engineer's mechanical task ran on Sonnet, and a small diff's security review could. Mechanical work by other agents ran on the CTO's model, a task that failed on Sonnet never moved up before reaching the owner, the most consequential documents ran on whatever the CTO ran, and effort was never set.

## Decisions (owner, in conversation)

| # | Topic | Decision |
|---|---|---|
| 1 | Model per job | One table in `board.md`, Tier, for every dispatch. Judgment work inherits the CTO's model; mechanical work runs on Sonnet; read-only lookups on Haiku. |
| 2 | Going up | A dispatch on a cheaper model that returns `blocked`, or whose task keeps a load-bearing finding after the first fix round, is dispatched again on the CTO's model on the same branch before it reaches the owner. The `Metrics:` tier records both, `<first>→<second>`. |
| 3 | Floor | The TRD, the threat model and the design system never run below Opus, even when the CTO does. |
| 4 | Effort | `high` for the TRD, the threat model and a `fix` engineer's root cause; the default elsewhere. |

## Decided without a question

- The brief is written in the CTO's own session, so the floor cannot reach it through a dispatch. A CTO below Opus asks once, at the start of a brief, Sprint 0, `takeover` or `migrate`, whether to switch the session to Opus or Fable first.
- Going up happens once per dispatch. A `blocked` because the work was too hard is re-dispatched on the CTO's model and is not a fix round; a `blocked` from outside the work (a lock, a secret, an owner step) goes to the owner. A load-bearing finding after the first fix round makes the second fix round a new dispatch on the CTO's model, so a task still reaches the owner after two fix rounds.
- The new agent continues the old one's progress file and PR; the CTO keeps its id for every later message.
- A dispatch that fits several rows takes the highest. The TRD fold at the retro and a spike's ADR are TRD writing, so they are Floor; a security review is Mechanical only for a PR whose whole diff is small.
- The plan board shows an escalated tier as both short ids, `sonnet-5-5→opus-5-5`, and counts it as its own tier in the header.
- Model names on the Agent call are the aliases the tool accepts (`sonnet`, `opus`, `haiku`); the `Metrics:` line keeps full model ids.
