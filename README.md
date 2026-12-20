# langgraph-agents

Reference implementations of agentic patterns on **LangGraph**: from graph-runtime fundamentals to multi-agent systems, durable execution, harnesses, evals and production concerns. Roughly 50 projects, built in order of difficulty.

Pinned: langgraph 1.3.5 · langchain 1.7.0 · Python 3.12

## Quickstart

```powershell
uv sync
uv run pre-commit install
uv run python foundations\exercises\ex01_hello_graph.py
uv run pytest
```

Live-LLM examples need a `.env` with API keys (never committed).

## Layout

| Path | Contents |
|---|---|
| `foundations/` | State, nodes, edges, control flow, subgraphs, functional API: notes (Hinglish) + 12 runnable exercises |
| `projects/` | End-to-end agent projects, one folder each with its own README |
| `docs/roadmap.md` | Full roadmap: 11 categories, 50-project plan |
| `CONTRIBUTING.md` | Dev setup: uv, ruff, pytest, pre-commit |
| `.reference/` | Local mirror of official docs (gitignored) |

## Reference docs mirror

`.reference/` is not in the repo. To rebuild it, download the `.md` pages listed in
`https://docs.langchain.com/_llms/agent-runtime/build/python.txt` into `.reference/docs/oss/python/`.
`foundations/build_foundation.py` needs it.
