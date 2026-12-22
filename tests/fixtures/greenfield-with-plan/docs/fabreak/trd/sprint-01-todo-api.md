# Sprint 01 TRD: Todo API

> Summary for the owner: The three functions of the PRD in one module, no new decisions.
PRD: docs/fabreak/prd/sprint-01-todo-api.md · Architecture: docs/fabreak/trd/sprint-00-architecture.md · Status: approved 2026-10-01

## Drivers

None beyond the architecture TRD.

## Design

`createTodo`, `completeTodo` and `listTodos` in `src/todo.js`, over one in-memory array.

### Doors

Two-way: the array lives inside the module.

### Seams

The three functions are the seams; tests go through them.

## New decisions

| Decision | Short reason | Detail |
|---|---|---|

## Security

No trust boundary: the caller runs in the same process.

## Testing strategy

| Test idea | Level (unit, integration, e2e, exploratory) | Seam or file |
|---|---|---|
| T1 | unit | test/todo.test.js |
| T2 | unit | test/todo.test.js |
| T3 | unit | test/todo.test.js |
