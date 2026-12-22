# Todo API Brief

> Summary: A minimal in-memory todo API for one user: create a todo, complete it, list them. It is the smallest product fabreak can run a sprint on.

## Problem and opportunity

A user wants to note small things to do and see which are still open.

## Users

One user, calling the API from code.

## Goals and success metrics

- Every function in the PRD has a passing test by the end of Sprint 01.

## Scope and non-goals

In: create, complete, list. Out: persistence, several users, deleting a todo.

## Constraints

Node.js, no dependencies.

## Assumptions and risks

- One user is enough for now; validated at the Sprint 01 review.

## Stack

Template: none. Profile: none. Node.js, no framework; this fixture has no ADR.

## Roadmap

| Sprint | Goal (one sentence) | Vertical slice | PRD |
|---|---|---|---|
| 1 | The todo API from the PRD, test-first. | create, complete and list in memory | docs/fabreak/prd/sprint-01-todo-api.md |

## Changes

## Decision log

## Terms

| Term | Meaning in this product | Avoid |
|---|---|---|
| Todo | One item a user wants done. Has a title and a state. | task, item |
| State | `open` or `done`. A todo starts `open`. | status |
| List | All todos of one user, ordered by creation. | collection |
