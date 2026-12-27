# P01 Design: Scale Tiers

## 1. Scale of the agentic application

Assumptions (estimates, not measured): each user does 2 chats/day, each chat has 4 turns, each turn makes 2-3 LLM calls, each LLM call takes about 3 seconds.

| | Seed | Spike | Scale |
|---|---|---|---|
| Who | New product, 0-100 users | Startup, 10k+ DAU, after a growth spike | Large company, millions of customers |
| Turns/day | ~150 | ~100,000 | ~20,000,000 |
| Peak turns/sec | ~0 | ~10 | ~2,000 |
| LLM calls/sec (peak) | ~0 | ~25 | ~5,000 |
| In-flight LLM calls (3s each) | ~1 | ~75 | ~15,000 |
| Main pain | Make it work | Provider rate limit, latency, cost | Tenancy, compliance, uptime, budget |

- Moving Seed -> Spike breaks rate limits and cost.
- Moving Spike -> Scale creates security, governance and reliability issues.

## 2. Decisions

### Model Selection
- **Seed:** any small model, or even an expensive one, because volume is tiny. The only requirement is reliable tool calling and structured output.
- **Spike:** cost and latency will force a cheaper and faster model. Keep a check on rate limit issues.

### Memory
- **Seed:** InMemory checkpointer. A server restart removes all memory.
- **Spike:** use PostgreSQL. The LangGraph Postgres checkpointer keeps conversations alive across restarts and shares them across many processes.

### Tools
- **Seed:** a simple direct call to the existing order system, stubbed with a dictionary while building.
- **Spike:** same order API, now with timeouts, retries and caching, because load grows and the API can be slow or fail.

### Runtime
- **Seed:** one Docker container with one process handling requests simply (monolithic).
- **Spike:** several containers behind a load balancer, with async workers, because each model call takes seconds and would block others.

### Rate Limit
- **Seed:** 429 errors will not be a problem. Just watch the monthly bill.
- **Spike:** when many users start coming, the model provider will return 429 errors. Mitigation: "retry with backoff", "fall back to another model", and a "shared rate limiter across containers".

### Reliability
- **Seed:** on failure, apologize and set `needs_human` to True.
- **Spike:** timeouts, retries and a circuit breaker, so a failing order system does not take everything down.

Retry is safe only when the call is read-only. Never blindly retry a call that moves money, such as a refund, because a retry can charge the customer twice.

### Security
- **Seed:** OAuth, JWT tokens, API keys in `.env`, never in code.
- **Spike:** the order tool checks that the order belongs to the logged-in user, so nobody can see another customer's orders. User input is also treated as untrusted.

### Observability
- **Seed:** simple logs of each conversation and tool call.
- **Spike:** logs, metrics and traces, with alerts on errors, latency and cost.
