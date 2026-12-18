# Sprint 01 Plan

**Goal:** The todo API from the PRD, test-first.
**PRD:** docs/fabreak/prd/sprint-01-todo-api.md · **TRD:** docs/fabreak/trd/sprint-01-todo-api.md

### Task 1: createTodo and listTodos

Depends on: none
Files: src/todo.js, test/todo.test.js
Seam: `createTodo`, `listTodos` in src/todo.js; test/todo.test.js
Covers: US1, AC1.1, US3, AC3.1, T1

- [x] **Step 1: Failing test for createTodo and listTodos**
- [x] **Step 2: Minimal implementation**
- [x] **Step 3: Commit**

### Task 2: completeTodo

Depends on: Task 1
Files: src/todo.js, test/todo.test.js
Seam: `completeTodo` in src/todo.js; test/todo.test.js
Covers: US2, AC2.1, AC2.2, T3

- [ ] **Step 1: Failing test: completeTodo sets state to done**
- [ ] **Step 2: Failing test: unknown id throws**
- [ ] **Step 3: Minimal implementation**
- [ ] **Step 4: Commit**

### Task 3: Empty title throws

Depends on: Task 2
Files: src/todo.js, test/todo.test.js
Seam: `createTodo` in src/todo.js; test/todo.test.js
Covers: AC1.2, T2

- [ ] **Step 1: Failing test: createTodo("") throws**
- [ ] **Step 2: Minimal implementation**
- [ ] **Step 3: Commit**
