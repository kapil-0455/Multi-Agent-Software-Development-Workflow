# Agent specifications

## Planner Agent

**Input:** user story, requested stack, constraints, and any plan revision feedback.

**Output:** machine-readable plan covering requirement analysis, architecture, stack, data model, API design, project file structure, ordered tasks and dependencies, test strategy, edge cases, and acceptance criteria.

The Planner identifies missing details as assumptions. The human reviewer may approve the plan, request a revision, or reject it.

## Coding Agent

**Input:** original story, approved plan, current workflow workspace, and review feedback.

**Output:** implementation summary and a bounded set of text files, written beneath the workflow's generated workspace.

The agent cannot write outside that workspace, generate `.env`/`.git` content, or execute model-supplied shell commands. Human feedback is included in the next refinement request. The MVP allows at most three refinement iterations.

## Human reviewer

The human remains the decision authority. They inspect the plan, generated files, test report, requirements, acceptance criteria, and event history. Decisions are approve, request changes, reject, or revise plan. Non-approval decisions require actionable feedback.

## LLM provider

The MVP defaults to Groq's OpenAI-compatible chat completions endpoint. Configure `GROQ_API_KEY` and `LLM_MODEL`; `LLM_BASE_URL` remains available for compatible endpoints. The default model is `openai/gpt-oss-20b`. Structured JSON output is validated by Pydantic before use.
