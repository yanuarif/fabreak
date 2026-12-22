# Sprint 01: Todo API

> Summary: Create a todo, complete it and list them, in memory, for one user.
Brief: docs/fabreak/brief.md · Roadmap row: 1 · Status: approved 2026-10-01

## Description

Three functions in `src/todo.js`.

## Problem

There is no way to note a todo and see whether it is done.

## Why

The owner asked for it as the first slice.

## Success

Every acceptance criterion below has a passing test.

## Audience

The one user of the API.

## User stories

### US1: Create a todo

As a user, I want to create a todo with a title, so that I remember it.
Acceptance criteria:
- AC1.1 `createTodo(title)` returns `{ id, title, state: "open" }`.
- AC1.2 An empty title throws.

### US2: Complete a todo

As a user, I want to mark a todo done, so that I see what is left.
Acceptance criteria:
- AC2.1 `completeTodo(id)` sets `state` to `done`.
- AC2.2 An unknown id throws.

### US3: List todos

As a user, I want to list my todos, so that I see all of them.
Acceptance criteria:
- AC3.1 `listTodos()` returns todos in creation order.

## What

No screens.

## Scope

In: the three functions. Out: persistence, several users.

## Test ideas

| Id | Story | Idea | Kind (normal, edge, negative, abuse) |
|---|---|---|---|
| T1 | US3 | three todos come back in creation order | normal |
| T2 | US1 | an empty or whitespace-only title | negative |
| T3 | US2 | completing a todo twice | edge |
