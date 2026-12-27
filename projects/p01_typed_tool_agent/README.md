# P01: Typed Tool Agent

This agent takes a customer's order question, looks up the order with a typed tool and returns a structured answer that the application can use directly. It keeps the conversation history per thread, so follow-up questions work without repeating the order ID.


## Quick start

### Offline demo (no API key)

`uv run python run_p01.py`

### Tests

`uv run pytest`

## Example message trail

```
HumanMessage: "A100 kahan hai?"
AIMessage: tool_call lookup_order(order_id="A100")
ToolMessage: status=shipped, delivered_days_ago=None, eta=Friday
AIMessage: tool_call SupportAnswer(answer="Your order has shipped", order_id="A100", needs_human=False)
→ structured_response: SupportAnswer(...)
```

## Design decisions
We made three decisions:

1. **Structured output (`ToolStrategy(SupportAnswer)`).** The answer comes back as a typed object with `answer`, `order_id` and `needs_human`, not as free text. The app can use the fields directly, and `needs_human` gives a clear escalation signal.
2. **Thread memory (`thread_id` + checkpointer).** Each conversation has its own `thread_id`, and the checkpointer keeps its history, so follow-up questions work without repeating the order ID. Seed uses `InMemorySaver`; Spike would move this to Postgres.
3. **Scripted fake model for demo and tests.** Tests and the demo use a model with pre-written replies. They run offline, cost nothing, and give the same result every time. They check the wiring (tools, memory, structured output), not the model's own judgment.

## What went wrong

- **Memory test was wrong:** it built a new agent on each call and repeated the order ID in the second question, so it did not test memory. Rewrote it to reuse one agent and omit the ID.
- **Serde warning:** the checkpointer warned about deserializing `SupportAnswer`, an unregistered type. Fixed with `JsonPlusSerializer` and an explicit allow-list.
- **Tool naming:** the function was first named `lookup_orders`, so the import failed. Renamed to `lookup_order`.
- **Placeholder test:** the test file started with an old test that used the wrong API. Replaced it with tests that match the agent.
- **Lint did not catch everything:** ruff passed while a test key contained a typo (`"con tent"`). Only pytest caught it.

## Project structure

- `p01_schemas.py`: the `SupportAnswer` output model.
- `p01_tools.py`: the `lookup_order` and `refund_policy` tools and the sample order data.
- `p01_agent.py`: `build_agent`, which wires the model, tools, structured output and memory.
- `run_p01.py`: offline demo that runs the agent with a scripted model.
- `test_p01_agent.py`: pytest tests for the tools, structured output and memory.
- `BRIEF.md`: the project brief and scenarios.
- `DESIGN.md`: design decisions for Seed, Spike and Scale.
- `MISTAKES.md`: a log of mistakes and what they taught.
