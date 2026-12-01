# Architecture

## Phase 1 MVP

The React dashboard submits a story to the FastAPI service. PostgreSQL stores workflow state, structured plans, review decisions, and timestamped events. LangGraph routes one stage at a time: Planner or Coding Agent. Human decisions are explicit API checkpoints between stages, so the Coding Agent cannot run until the plan is approved.

```text
React dashboard
   | REST
FastAPI workflow API ---- PostgreSQL (workflows, events, reviews)
   |
LangGraph stage router
   +-- Planner Agent -> plan approval checkpoint
   +-- Coding Agent -> generated/<workflow-id>/
                           |
                     Docker sandbox -> test report
                           |
                     Human code review -> approve / feedback loop
```

The MVP stores checkpoints in PostgreSQL and reconstructs work from the current workflow row. Code generation writes only under `WORKSPACE_ROOT/<workflow-id>`. Generated code is mounted read-only in a container with no network, dropped capabilities, read-only root filesystem, and CPU, memory, and process limits. If Docker is unavailable, generated code is not run on the API host and the reviewer is told that isolated testing was not configured.

## Human approval gates

1. A story is stored as `STORY_RECEIVED`.
2. The Planner Agent returns a structured plan and the workflow becomes `PLAN_READY`.
3. The human approves, requests plan changes, or rejects it.
4. Only approval advances the workflow to `IMPLEMENTATION`.
5. The Coding Agent writes files, the isolated runner reports test results, and the human reviews the plan and generated source.
6. The human approves, requests a bounded refinement, rejects, or asks for plan revision.

Every state transition records its actor, timestamp, and details. The MVP does not push branches or merge code. Those are Phase 2 capabilities and remain behind human approval in the specification.

## Configuration and trust boundaries

- LLM provider base URL, model, and API key are server-side settings. Keys are never sent to the browser.
- The UI is a local, single-user MVP and has no account or authorization system. Do not expose it to an untrusted network.
- The Docker daemon must be available to the API process for test execution. Do not expose an unrestricted daemon socket to a network-facing API. A production deployment should use a dedicated sandbox service with narrowly scoped credentials.
- Generated files are read-only during test execution. The sandbox has no network access.
