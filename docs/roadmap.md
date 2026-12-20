# LangGraph Pro Study Plan

Goal: become a pro with LangGraph, LangChain 1.x and the Deep Agents harness, then build 50 agentic projects.
Prior experience: MAF and other agentic frameworks, not in depth.
Docs mirror: `.reference/docs/oss/python/`. Community and release notes: `.reference/github/`.

Pinned versions as of 2026-12-20 (PyPI): langgraph 1.3.5, langchain 1.7.0, langchain-core 1.9.5, deepagents 0.7.53, langgraph-sdk 0.4.17. Python 3.11 or later.

Stack: Runtime = LangGraph. Framework = LangChain 1.x (`create_agent`, middleware). Harness = Deep Agents. Hosted = LangSmith Managed Agents.

Legend: [have] = already in `.reference/docs/`. [fetch] = still to download.

---

## 1. Foundations
- LangChain 1.x: models, messages, tools, structured output, `create_agent`
- Docs [have]: `langchain/{overview,quickstart,philosophy,models,messages,tools,structured-output,agents}`, `langgraph/{overview,quickstart,workflows-agents}`
- Docs [have]: `migrate/{langchain-v1,langgraph-v1}` (avoids pre-1.0 patterns)

## 2. Graph runtime
- State and reducers, nodes, edges, Send/Command, subgraphs, functional API, Pregel
- Docs [have]: `langgraph/{thinking-in-graph-api,graph-api*,use-graph-api,graph-api-*,functional-api,pregel,use-subgraphs}`

## 3. Durability
- Checkpointers, threads, memory (short and long term), interrupts, time travel, fault tolerance
- Docs [have]: `langgraph/{persistence,checkpointers,add-memory,stores,interrupts,use-time-travel,fault-tolerance}`, `langchain/{short-term-memory,long-term-memory}`, `concepts/memory`

## 4. Multi-agent
- Subagents, handoffs, skills, router, custom workflows; trade-offs of context isolation, cost and parallelism
- Docs [have]: `langchain/multi-agent/*`, `migrate/langgraph-supervisor`

## 5. Context and control
- Middleware, context engineering, guardrails, permissions
- **Security (gap):** prompt injection, tool permissioning, secrets handling, sandbox boundaries
- **Cost and latency (gap):** token budgeting, prompt caching, model routing, fallbacks, summarization
- Docs [have]: `langchain/{middleware,context-engineering,guardrails}`, `concepts/context`, `deepagents/{permissions,context-engineering}`
- Docs [fetch]: LangSmith security and cost pages; LLM Gateway pages

## 6. Harness (Deep Agents)
- Planning, virtual filesystem, backends, subagents (sync, async, dynamic), skills, profiles
- **Sandboxes and code execution (gap):** sandboxes, interpreters, browser-use
- Docs [have]: `deepagents/*` (36 pages), `langchain/deep-agent-from-scratch`, `deepagents/comparison`
- Docs [have]: Deep Agents Code CLI in `.reference/docs/oss/deepagents/code/`

## 7. Integration
- **Agent protocols (gap):** MCP, A2A, ACP, AG-UI
- **Data layer (gap):** vector stores, RAG variants, Postgres and Redis checkpointers and stores
- **Frontend and UX (gap):** streaming UI, generative UI, voice, multimodal
- Docs [have]: `langchain/{mcp,retrieval-optimization,chunking,knowledge-base,sql-agent,voice-agent,ui}`, `deepagents/{acp,ag-ui,rag,retrieval,multimodal,frontend}`, `langgraph/{agentic-rag,sql-agent,frontend,ui}`, `integrations/*`
- Docs [fetch]: A2A material (not in the Python index); provider and vector-store integration pages beyond the 26 mirrored

## 8. Production
- Local server, Studio, deployment, application structure, Managed Agents, observability
- **Evals (gap):** trajectory evals, rubrics, LLM-as-judge, regression suites, datasets
- Docs [have]: `langgraph/{local-server,studio,deploy,application-structure,test,observability}`, `langchain/{deploy,test,observability}`, `deepagents/{going-to-production,rubric,benchmarks}`, `common-errors`
- Docs [fetch]: LangSmith Managed Agents, evaluation and datasets, Agent Server and deployment docs

## 9. Ecosystem integrations (explore and share)
Goal: put agents where people actually work, and share them. Each project here ships something usable by others.
- **Slack:** bot with events and slash commands, threaded conversations, approval buttons wired to LangGraph interrupts (HITL), scheduled digests
- **VS Code extension:** editor front end for an agent (chat panel or participant) talking to a LangGraph server; the ACP editor protocol; publish or sideload the `.vsix`
- **Claude Code and coding agents:** author an MCP server, a skill and hooks that call our graphs; compare with Deep Agents Code
- **Developer tools:** GitHub (PR review and issue triage agent), Jira or Linear, Notion
- **Personal ops:** Gmail and Google Calendar agents, Telegram or Discord bot
- **Triggers and surfaces:** webhooks, cron schedules, a web UI over AG-UI streaming
- **Sharing:** every project gets a README, demo GIF, `.env.example` and a one-command run, so it can be posted or published
- Docs [have]: `deepagents/{acp,ag-ui,frontend}`, `langchain/{mcp,ui,frontend}`, `integrations/*`, `oss/deepagents/code/*`
- Docs [fetch]: Slack (Bolt), VS Code extension API, GitHub and Google API docs, MCP spec and SDK, taken per project

## 10. ML-powered agents (optimize and go next level)
Goal: replace expensive or guessy LLM steps with measured, learned components, and use data from our own runs to improve.
- **Learned routing:** embeddings plus a small classifier instead of an LLM call to choose a branch or subagent
- **Retrieval upgrades:** reranking, hybrid search, fine-tuned or domain embeddings, semantic cache for repeated queries
- **Cost-aware model selection:** bandit or predictor that picks a model per task from quality, cost and latency history
- **Trace mining:** export traces, cluster failure modes, detect anomalies, and turn them into regression tests
- **Judge calibration:** compare an LLM judge against human labels and report agreement before trusting it
- **Prompt and program optimization:** use eval data to tune prompts or few-shot examples automatically, and keep only gains that hold on held-out cases
- **Distillation:** collect good trajectories, then fine-tune a small model for one node (classification, extraction) and compare quality and cost
- **Classical ML as tools:** agents that call scikit-learn or time-series models (forecasting, scoring, anomaly detection) and explain the results
- **Guardrail classifiers:** prompt-injection and PII detectors as middleware, with measured precision and recall
- **Feedback loops:** turn HITL approvals and rejections from Slack into preference data
- Rule: every ML project reports a baseline, the improvement and the cost of getting it, so we know it was worth it
- Docs [have]: `langchain/{retrieval-optimization,chunking}`, `deepagents/{rubric,benchmarks}`
- Docs [fetch]: LangSmith datasets, evals and trace export; external library docs (scikit-learn, sentence-transformers, optimization libraries) per project

## 11. Comparison and capstones
- **Cross-framework comparison (gap):** MAF, Claude Agent SDK, CrewAI, AutoGen/AG2, OpenAI Agents SDK
- For each concept, write a mapping note: LangGraph term, the equivalent in the other framework, and where they differ
- Docs [have]: `deepagents/comparison` (vs Claude Agent SDK only)
- Docs [fetch]: the other frameworks' own docs, taken as needed when we reach this stage

---

## Project allocation (50, to be detailed)
| Category | Projects |
|---|---|
| 1-2 Foundations and graph runtime | 6 |
| 3 Durability | 5 |
| 4 Multi-agent | 6 |
| 5 Context, control, security, cost | 5 |
| 6 Harness and sandboxes | 6 |
| 7 Integration (protocols, data, UX) | 4 |
| 8 Production and evals | 4 |
| 9 Ecosystem integrations (Slack, VS Code, GitHub, ...) | 6 |
| 10 ML-powered agents | 5 |
| 11 Capstones and framework comparisons | 3 |
| **Total** | **50** |

Estimated effort: about 385 hours (the original 300, about 35 for ecosystem work, about 40 for ML, and about 10 more for categories 1-2 after itemising them at 35 hours in `foundations/00_START_HERE.md`), including debugging slack. At 15 hours a week that is roughly 26 weeks. Weekly hours not yet confirmed; this assumes 15.

Spine project: one agent grows through every category (graph, memory, HITL, multi-agent, harness, Slack and VS Code front ends, ML-optimized routing, deployed with evals). The other projects are independent exercises around it.

Each project gets: goal, concepts exercised, docs to read first, definition of done.

## Still to do
1. Download the [fetch] docs above (LangSmith Managed Agents, evals, deployment, integrations, API reference).
2. Write `requirements.txt` with the pinned versions.
3. Expand the project table into 50 concrete project briefs.
