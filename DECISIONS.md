---

## Architecture Overview

The project is a Django REST API that exposes endpoints for running and reviewing codebase research sessions. A user submits a public GitHub repository URL and a natural language question. The backend clones the repository locally, creates a ResearchSession, and starts a small AI agent loop.

The agent has access to a limited set of tools: list_files, read_file, search_code, save_finding, and get_previous_findings. Each tool call is logged to the database. Important conclusions are stored as Finding records. The final answer is saved in the ResearchSession.

I intentionally avoided building a frontend or CLI because the task specifically asked for a REST API and no frontend is needed.

## Database Schema Rationale

The schema has four main models:

- Repository: stores each researched repository once.
- ResearchSession: stores each question asked against a repository.
- Finding: stores useful evidence discovered by the agent.
- ToolCallLog: stores a transparent audit trail of the agent’s actions.

This separation keeps the database normalized enough for review zand also being simple. Finding is separate from ToolCallLog because not every tool result is an important conclusion. ToolCallLog is for observability; Finding is for knowledge reuse.

## Agent Design

The agent uses a controlled multi-step loop. At each step, the LLM returns a JSON action. The backend validates the action and executes the requested tool. The tool result is added back into the conversation history, allowing the agent to decide the next step.

The agent stops when it returns a final_answer or when MAX_AGENT_STEPS is reached. This prevents infinite loops and controls cost.

## Context Management

The agent does not send the whole repository to the LLM. It first lists files or searches for relevant symbols, then reads only selected files. File reads are truncated using MAX_FILE_CHARS. This reduces token usage and improves latency.

## Cost and Latency

I used Gemini Flash/Flash-Lite because it has a free developer API tier and is fast enough for this workflow. I also limited the number of agent steps and file size to avoid unnecessary token usage.

## AI Tool Usage

I used ChatGPT to plan the architecture, generate initial Django boilerplate, and review edge cases. I manually reviewed and edited the database models, tool design, and agent loop to make sure the implementation stayed understandable and aligned with the task. AI was most useful for creating repetitive boilerplate, but I made the final decisions around schema design, stopping conditions, and trade-offs.

## Limitations

- The current implementation runs research synchronously.
- Search is keyword-based, not vector-based.
- The agent may miss references if symbols are named indirectly.
- There is no authentication or multi-user support.
- Error handling is intentionally minimal for the scope of the task.
- Large repositories may require multiple searches
- Search is simple substring search, not semantic vector search

## What I Would Improve With More Time

I would move research execution to Celery, add PostgreSQL, add vector embeddings for semantic code search, improve line-number extraction, and add better evaluation tests using fixed repositories and expected answers.
