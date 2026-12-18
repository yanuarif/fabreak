# Todo API architecture TRD

> Summary for the owner: One module, `src/todo.js`, with an in-memory array. Nothing is stored between runs.

## Context and scope

The brief: docs/fabreak/brief.md.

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

### Seams

The module's exported functions.

## Decisions

| # | Decision | Short reason | Detail |
|---|---|---|---|

## Cross-cutting concerns

### Security

No trust boundary: the caller runs in the same process.

### Observability

None.

## Sprint TRDs

| Sprint | TRD | Folded |
|---|---|---|
| 01 | [sprint-01-todo-api](sprint-01-todo-api.md) | not yet |

## History
