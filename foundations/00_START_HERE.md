# LangGraph Foundations - Yahan se shuru karo

Yeh [docs/roadmap.md](../docs/roadmap.md) ki **Category 1 (Foundations)** aur **Category 2 (Graph runtime)** ka study material hai. Notes Hinglish mein hain, aur ek dhaba kitchen ki kahani poore course mein chalti hai.

Sab kuch **langgraph 1.3.5, langchain 1.7.0, langchain-core 1.9.5** par bana hai ([pyproject.toml](../pyproject.toml), [uv.lock](../uv.lock)). 11 offline exercises aur notes ke saare `python` examples chala kar check kiye gaye. `ex10` ko live API key chahiye; uska abhi sirf `--dry` check hua hai.

## Kitna time: lagbhag 35.1 h

| Type | Matlab | Time |
|---|---|---|
| **R** | Read | 14.1 h (40%) |
| **B** | Build | 15.0 h (43%) |
| **X** | Break it | 2.3 h (7%) |
| **V** | Verify / write-up | 3.7 h (10%) |

10 ghante/hafta par lagbhag 3.5 hafte, 15 par 2.3 hafte. Yeh estimates hain; pehle do modules ke baad apni speed se adjust karo.

## Pehle 10 minute

PowerShell mein, repo root (`LangGraph`) se:

```powershell
uv run python foundations\exercises\ex01_hello_graph.py
```

Phir [note 01](notes/01_mental_model.md) padho aur [tracker.html](tracker.html) browser mein kholo.

## Har module kaise karein

1. **Note padho.** Pehle kahani samjho, phir docs.
2. **Docs padho.** Jo pages module mein likhe hain, bas wahi.
3. **Predict karo, phir exercise chalao.** Output pehle kaagaz par likho.
4. **Todo.** Break-it task mein jaan-boojh kar error lao.
5. **Note band karke 5 lines likho.** Phir 'Khud ko test karo' ke sawaal.

Exercise ke `TASK` ke jawab [09_task_solutions.md](notes/09_task_solutions.md) mein hain. Pehle khud try karo.

## Modules ek nazar mein

| Module | Topic | Time | Note | Kab samjhein ki ho gaya |
|---|---|---|---|---|
| **M0** | Setup and sanity check | 1.0 h | - | ex01 {'text': 'ab'} print kare aur versions sahi dikhein. |
| **M1** | Mental model: runtime vs framework vs harness | 2.2 h | [01_mental_model.md](notes/01_mental_model.md) | Bina notes dekhe LangGraph, LangChain aur Deep Agents ka farak aur 5 v1 changes bata pao. |
| **M2** | LangChain 1.x foundations | 6.2 h | [02_langchain_foundations.md](notes/02_langchain_foundations.md) | Blank file se tool wala agent, memory aur typed output ke saath bana pao. |
| **M3** | Graph API core: state, nodes, edges | 5.0 h | [03_graph_state_nodes_edges.md](notes/03_graph_state_nodes_edges.md) | Calculator agent blank file se ban jaye aur har reducer ki wajah bata pao. |
| **M4** | Control flow: branches, loops, Send, Command | 5.0 h | [04_control_flow_send_command.md](notes/04_control_flow_send_command.md) | Edge, Command ya Send: sahi chuno aur wajah do. |
| **M5** | Node reliability: retry, timeout, errors, cache | 2.7 h | [05_node_reliability.md](notes/05_node_reliability.md) | Default retry list yaad ho aur ek idempotent node bana pao. |
| **M6** | Functional API and the Pregel runtime | 3.0 h | [06_functional_api_and_pregel.md](notes/06_functional_api_and_pregel.md) | Resume = replay samjha pao, aur @task kab zaroori hai bata pao. |
| **M7** | Subgraphs and workflow patterns | 4.5 h | [07_subgraphs_and_workflow_patterns.md](notes/07_subgraphs_and_workflow_patterns.md) | Problem sunte hi pattern ka naam, aur subgraph / task / node mein se sahi chunav. |
| **M8** | Capstone and consolidation | 5.5 h | [08_cheatsheet_and_pitfalls.md](notes/08_cheatsheet_and_pitfalls.md) | Capstone live chale, aur core primitives blank file se likh pao. |

## Task board

### M0 - Setup and sanity check  (1.0 h)

**Goal:** Version-pinned environment aur ek chalta hua graph.
**Ho gaya jab:** ex01 {'text': 'ab'} print kare aur versions sahi dikhein.

| # | Type | Min | Task | Docs (under `.reference/docs/oss/python/`) | Exercise |
|---|---|---|---|---|---|
| 0.1 | B | 20 | Create venv, install pinned requirements.txt (Python 3.11+) | - | - |
| 0.2 | B | 10 | Run ex01_hello_graph.py; print installed versions | - | ex01 |
| 0.3 | B | 15 | Create provider API key + local .env (never commit); optional LangSmith key for tracing | - | - |
| 0.4 | R | 15 | Read install + LangChain and LangGraph overviews | `langchain/install.md`<br>`langchain/overview.md`<br>`langgraph/overview.md` | - |

### M1 - Mental model: runtime vs framework vs harness  (2.2 h)

**Goal:** Kaunsi layer kab, aur purana code kaise pehchano.
**Ho gaya jab:** Bina notes dekhe LangGraph, LangChain aur Deep Agents ka farak aur 5 v1 changes bata pao.

| # | Type | Min | Task | Docs (under `.reference/docs/oss/python/`) | Exercise |
|---|---|---|---|---|---|
| 1.1 | R | 35 | Runtimes, frameworks, harnesses; providers and models | `concepts/products.md`<br>`concepts/providers-and-models.md` | - |
| 1.2 | R | 25 | LangChain philosophy + component architecture | `langchain/philosophy.md`<br>`langchain/component-architecture.md` | - |
| 1.3 | R | 30 | v1 migration guides (create_react_agent -> create_agent, namespace, content blocks) | `migrate/langgraph-v1.md`<br>`migrate/langchain-v1.md` | - |
| 1.4 | R | 15 | Backward compatibility policy | `langgraph/backward-compatibility.md` | - |
| 1.5 | V | 25 | Write a 1-page layer diagram + a MAF-to-LangGraph mapping stub (fill it in as you learn) | - | - |

### M2 - LangChain 1.x foundations  (6.2 h)

**Goal:** Model, messages, tools, structured output aur create_agent par haath saaf.
**Ho gaya jab:** Blank file se tool wala agent, memory aur typed output ke saath bana pao.

| # | Type | Min | Task | Docs (under `.reference/docs/oss/python/`) | Exercise |
|---|---|---|---|---|---|
| 2.1 | R | 40 | Models: init_chat_model, invoke/stream/batch, parameters | `langchain/models.md` | - |
| 2.2 | B | 30 | Standalone model calls (invoke, stream, batch) with your provider | - | ex10 |
| 2.3 | R | 35 | Messages: types, content blocks, tool calls, usage metadata | `langchain/messages.md` | - |
| 2.4 | R | 50 | Tools: @tool, schema, context access, execution, error handling | `langchain/tools.md` | - |
| 2.5 | R | 35 | Structured output: ProviderStrategy vs ToolStrategy | `langchain/structured-output.md` | - |
| 2.6 | R | 45 | Agents (create_agent, state, streaming) + runtime | `langchain/agents.md`<br>`langchain/runtime.md`<br>`langchain/quickstart.md` | - |
| 2.7 | B | 75 | Tool loop haath se (ex09), phir create_agent offline: ToolRuntime, tool errors, memory, structured output (ex12) | - | ex09, ex12 |
| 2.8 | B | 45 | PROJECT P01: typed tool agent (2 tools, memory via thread_id, Pydantic structured output) | - | ex10 |
| 2.9 | X | 20 | Break it: tool raises, bad tool args, unknown tool, provider switch | - | - |

### M3 - Graph API core: state, nodes, edges  (5.0 h)

**Goal:** Kisi bhi workflow ko state, nodes aur edges mein tod pao, aur updates ka result predict kar pao.
**Ho gaya jab:** Calculator agent blank file se ban jaye aur har reducer ki wajah bata pao.

| # | Type | Min | Task | Docs (under `.reference/docs/oss/python/`) | Exercise |
|---|---|---|---|---|---|
| 3.1 | R | 45 | Graph API overview: graphs, super-steps, StateGraph, compile, state, reducers | `langgraph/graph-api.md` | - |
| 3.2 | R | 45 | Define and update state: schemas, reducers, Overwrite, private state, Pydantic | `langgraph/graph-api-state.md` | - |
| 3.3 | B | 40 | Hello graph + reducers | - | ex01, ex02 |
| 3.4 | B | 30 | Input/output/private schemas and the streaming leak | - | ex03 |
| 3.5 | R | 35 | Nodes, edges, START/END, runtime context (re-read Nodes/Edges/Runtime context sections) | `langgraph/graph-api.md` | - |
| 3.6 | R | 25 | Visualization + build checklist | `langgraph/graph-api-visualize.md`<br>`langgraph/use-graph-api.md` | - |
| 3.7 | B | 60 | Official quickstart (calculator agent), then rebuild from memory | `langgraph/quickstart.md` | ex09 |
| 3.8 | X | 20 | Break it: mutate state in place, parallel writes with no reducer, invoke before compile | - | - |

### M4 - Control flow: branches, loops, Send, Command  (5.0 h)

**Goal:** Sequence, parallel, condition, loop, map-reduce: sab raaste bana pao.
**Ho gaya jab:** Edge, Command ya Send: sahi chuno aur wajah do.

| # | Type | Min | Task | Docs (under `.reference/docs/oss/python/`) | Exercise |
|---|---|---|---|---|---|
| 4.1 | R | 40 | Sequences, branches, parallel, defer, loops, recursion limit, async | `langgraph/graph-api-control-flow.md` | - |
| 4.2 | B | 45 | Parallel, defer, conditional, loop, recursion | - | ex04 |
| 4.3 | R | 40 | Send for map-reduce, Command for update+route | `langgraph/graph-api-send-command.md` | - |
| 4.4 | B | 40 | Send map-reduce and Command routing | - | ex05 |
| 4.5 | R | 45 | Thinking in the Graph API (email agent design walkthrough) | `langgraph/thinking-in-graph-api.md` | - |
| 4.6 | B | 60 | PROJECT P02: email triage graph (stub nodes, Command routing, human-review branch placeholder) | - | - |
| 4.7 | X | 30 | Break it: static edge + Command mix, Command(update=...) as input, runaway loop | - | - |

### M5 - Node reliability: retry, timeout, errors, cache  (2.7 h)

**Goal:** Nodes jo retry par safe hon, time mein bandhe hon, aur repeat par saste.
**Ho gaya jab:** Default retry list yaad ho aur ek idempotent node bana pao.

| # | Type | Min | Task | Docs (under `.reference/docs/oss/python/`) | Exercise |
|---|---|---|---|---|---|
| 5.1 | R | 30 | Configure nodes: runtime config, retry, timeout, error handler, defaults, caching, execution_info | `langgraph/graph-api-nodes.md` | - |
| 5.2 | B | 40 | Retry, error handler, timeout, cache, node defaults | - | ex06 |
| 5.3 | R | 20 | Fault tolerance: retries + timeouts sections only (rest belongs to Category 3) | `langgraph/fault-tolerance.md` | - |
| 5.4 | B | 45 | PROJECT P03: harden P02 with retry, timeout, error_handler and a cached doc-search node | - | - |
| 5.5 | X | 25 | Break it: timeout on a sync node, non-retryable exception, side effect before failure | - | - |

### M6 - Functional API and the Pregel runtime  (3.0 h)

**Goal:** Workflow likhne ka doosra tareeka, aur dono ke neeche ka engine.
**Ho gaya jab:** Resume = replay samjha pao, aur @task kab zaroori hai bata pao.

| # | Type | Min | Task | Docs (under `.reference/docs/oss/python/`) | Exercise |
|---|---|---|---|---|---|
| 6.1 | R | 45 | Functional API: entrypoint, task, resume, determinism, idempotency, pitfalls | `langgraph/functional-api.md` | - |
| 6.2 | B | 30 | entrypoint/task with interrupt and resume; `previous` memory | - | ex07 |
| 6.3 | R | 40 | Pregel runtime: actors, channels, plan/execute/update, DeltaChannel | `langgraph/pregel.md` | - |
| 6.4 | B | 40 | PROJECT P04: approval workflow written twice (Graph API and Functional API); write the trade-off note | - | ex07 |
| 6.5 | X | 25 | Break it: side effect outside a task, non-serializable task output, non-deterministic control flow | - | - |

### M7 - Subgraphs and workflow patterns  (4.5 h)

**Goal:** Graphs jodna, aur paanch standard patterns pehchanna.
**Ho gaya jab:** Problem sunte hi pattern ka naam, aur subgraph / task / node mein se sahi chunav.

| # | Type | Min | Task | Docs (under `.reference/docs/oss/python/`) | Exercise |
|---|---|---|---|---|---|
| 7.1 | R | 50 | Subgraphs: communication patterns, persistence modes, viewing and streaming | `langgraph/use-subgraphs.md` | - |
| 7.2 | B | 35 | Shared-key vs wrapper subgraphs, Command.PARENT, subgraph streaming | - | ex08 |
| 7.3 | R | 60 | Workflows and agents: chaining, parallelization, routing, orchestrator-worker, evaluator-optimizer | `langgraph/workflows-agents.md` | - |
| 7.4 | B | 90 | PROJECT P05: pattern gallery - all five patterns, scripted LLM first, then one live | - | ex11 |
| 7.5 | X | 20 | Break it: reducer double-count across a subgraph, wrong Command.PARENT annotation | - | - |
| 7.6 | V | 15 | Write the 'which pattern when' decision table | - | - |

### M8 - Capstone and consolidation  (5.5 h)

**Goal:** Sab kuch ek live project mein, phir pakka karna.
**Ho gaya jab:** Capstone live chale, aur core primitives blank file se likh pao.

| # | Type | Min | Task | Docs (under `.reference/docs/oss/python/`) | Exercise |
|---|---|---|---|---|---|
| 8.1 | B | 150 | PROJECT P06 (capstone): live email support agent - LLM classify, tools, structured output, Command routing, retries, one subgraph, rendered diagram, README | - | - |
| 8.2 | V | 45 | Recall test: note 08 ka 'sab kuch ek graph mein' aur Final 10, bina dekhe | - | - |
| 8.3 | V | 45 | Finish the LangGraph vs MAF mapping note; list 5 things you would do differently | - | - |
| 8.4 | V | 90 | Spaced revision: note 08 ka Din 3 / 7 / 21 plan (poore phase mein phaila hua) | - | - |

## Is phase ke 6 projects (50 mein se)

| ID | Project | Task | Pehle kya chahiye |
|---|---|---|---|
| P01 | typed tool agent (2 tools, memory via thread_id, Pydantic structured output) | 2.8 | - |
| P02 | email triage graph (stub nodes, Command routing, human-review branch placeholder) | 4.6 | M3, M4 |
| P03 | harden P02 with retry, timeout, error_handler and a cached doc-search node | 5.4 | P02 |
| P04 | approval workflow written twice (Graph API and Functional API); write the trade-off note | 6.4 | M3, M6 |
| P05 | pattern gallery - all five patterns, scripted LLM first, then one live | 7.4 | M4, M7 |
| P06 | live email support agent - LLM classify, tools, structured output, Command routing, retries, one subgraph, rendered diagram, README | 8.1 | Upar ka sab |

P02, P03 aur P06 ek hi email agent ko bada karte hain. Yahi **spine project** hai, jo saari 11 categories mein badhta rahega.

## Coverage map: kaunsa docs page kis task mein

| Docs page | Task |
|---|---|
| `concepts/products.md` | 1.1 |
| `concepts/providers-and-models.md` | 1.1 |
| `migrate/langgraph-v1.md` | 1.3 |
| `migrate/langchain-v1.md` | 1.3 |
| `langchain/overview.md` | 0.4 |
| `langchain/philosophy.md` | 1.2 |
| `langchain/install.md` | 0.4 |
| `langchain/component-architecture.md` | 1.2 |
| `langchain/quickstart.md` | 2.6 |
| `langchain/models.md` | 2.1 |
| `langchain/messages.md` | 2.3 |
| `langchain/tools.md` | 2.4 |
| `langchain/structured-output.md` | 2.5 |
| `langchain/agents.md` | 2.6 |
| `langchain/runtime.md` | 2.6 |
| `langgraph/overview.md` | 0.4 |
| `langgraph/quickstart.md` | 3.7 |
| `langgraph/thinking-in-graph-api.md` | 4.5 |
| `langgraph/graph-api.md` | 3.1, 3.5 |
| `langgraph/graph-api-state.md` | 3.2 |
| `langgraph/graph-api-nodes.md` | 5.1 |
| `langgraph/graph-api-control-flow.md` | 4.1 |
| `langgraph/graph-api-send-command.md` | 4.3 |
| `langgraph/graph-api-visualize.md` | 3.6 |
| `langgraph/use-graph-api.md` | 3.6 |
| `langgraph/functional-api.md` | 6.1 |
| `langgraph/pregel.md` | 6.3 |
| `langgraph/use-subgraphs.md` | 7.1 |
| `langgraph/workflows-agents.md` | 7.3 |
| `langgraph/backward-compatibility.md` | 1.4 |
| `langgraph/fault-tolerance.md` | 5.3 |

Yeh list script se check hoti hai: koi page chhoota toh build fail ho jaata hai.

## Notes mein kya nahi hai

- Har page ka saar hai, har option nahi. Multimodal, prompt caching, dynamic tools, headless tools aur server-side tools ke liye docs page kholo.
- Persistence, interrupts, streaming aur middleware yahan sirf zaroorat bhar hain. Unki gehrai agli categories mein hai.
- Docs ke kuch model names tumhare account par na chalein toh provider ki current list dekho.
