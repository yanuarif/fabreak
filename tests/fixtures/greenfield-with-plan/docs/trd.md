# Todo API TRD

> Summary for the owner: One module, `src/todo.js`, with an in-memory array. Nothing is stored between runs.

## Context and scope

The brief: docs/brief.md.

## Goals and non-goals

| Driver | Target | How it is proven |
|---|---|---|
| Simplicity | no dependencies | `package.json` has none |

## The actual design

### System context

The user's code calls the module in the same process.

### Containers

One Node.js module.

### Data model

Todo: `id`, `title`, `state`.

### Critical flows

None worth a diagram.

### APIs and integrations

`createTodo(title)`, `completeTodo(id)`, `listTodos()`.

### Deployment

Not deployed.

## Decisions

| # | Decision | Short reason | Detail |
|---|---|---|---|

## Cross-cutting concerns

### Security

No trust boundary: the caller runs in the same process.

### Observability

None.

## Testing strategy

| Test idea | Level (unit, integration, e2e, exploratory) | Seam or file |
|---|---|---|
| T1 | unit | test/todo.test.js |
| T2 | unit | test/todo.test.js |
| T3 | unit | test/todo.test.js |

## Sprint 01 design

The three functions are the seams; tests go through them.

## History
