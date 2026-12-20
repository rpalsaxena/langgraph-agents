"""EX06 - Node reliability: retry, error handler, timeout, cache, execution_info.

Concepts: RetryPolicy, error_handler + NodeError, timeout (async nodes only),
CachePolicy + InMemoryCache, set_node_defaults, runtime.execution_info.
Needs langgraph >= 1.2 for timeout / error_handler / set_node_defaults.
Run: python ex06_node_reliability.py
"""

import asyncio
import time

from langgraph.cache.memory import InMemoryCache
from langgraph.errors import NodeError, NodeTimeoutError
from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime
from langgraph.types import CachePolicy, Command, RetryPolicy
from typing_extensions import TypedDict


class State(TypedDict):
    result: str
    status: str


# 1) Retry: succeed on 3rd attempt, and SEE the attempt number ---------------
calls = {"n": 0}


def flaky(state: State, runtime: Runtime):
    calls["n"] += 1
    attempt = runtime.execution_info.node_attempt
    print(f"  flaky call #{calls['n']} (node_attempt={attempt})")
    if attempt < 3:
        raise ConnectionError("transient")
    return {"result": f"ok after {attempt} attempts"}


print("1) RetryPolicy")
g = (
    StateGraph(State)
    .add_node(
        "flaky",
        flaky,
        # ConnectionError default policy mein bhi retry hota hai (special case).
        # Explicit retry_on = sirf yahi error retry ho, baaki turant fail ho.
        retry_policy=RetryPolicy(max_attempts=5, initial_interval=0.01, retry_on=ConnectionError),
    )
    .add_edge(START, "flaky")
    .add_edge("flaky", END)
    .compile()
)
print("  ->", g.invoke({}))


# 2) Retries exhausted -> error_handler can compensate and route -------------
def always_fails(state: State):
    raise ConnectionError("down for good")


def handler(state: State, error: NodeError) -> Command:
    return Command(update={"status": f"compensated: {error.error}"}, goto="finalize")


def finalize(state: State):
    return {"result": "finalized after failure"}


print("\n2) error_handler")
g = (
    StateGraph(State)
    .add_node(
        "charge",
        always_fails,
        retry_policy=RetryPolicy(max_attempts=2, initial_interval=0.01, retry_on=ConnectionError),
        error_handler=handler,
    )
    .add_node("finalize", finalize)
    .add_edge(START, "charge")
    .add_edge("finalize", END)
    .compile()
)
print("  ->", g.invoke({}))


# 3) Timeout (ASYNC nodes only) -------------------------------------------------
async def slow(state: State):
    await asyncio.sleep(2)
    return {"result": "done"}


print("\n3) timeout")
g = (
    StateGraph(State)
    .add_node("slow", slow, timeout=0.3)
    .add_edge(START, "slow")
    .add_edge("slow", END)
    .compile()
)


async def run_timeout():
    try:
        await g.ainvoke({})
    except NodeTimeoutError as e:
        print("  caught NodeTimeoutError:", type(e).__name__)


asyncio.run(run_timeout())

# 4) Cache: same input -> node body skipped ------------------------------------
hits = {"n": 0}


def expensive(state: State):
    hits["n"] += 1
    time.sleep(0.2)
    return {"result": "computed"}


print("\n4) CachePolicy")
g = (
    StateGraph(State)
    .add_node("expensive", expensive, cache_policy=CachePolicy(ttl=60))
    .add_edge(START, "expensive")
    .add_edge("expensive", END)
    .compile(cache=InMemoryCache())
)
for i in range(3):
    t = time.perf_counter()
    g.invoke({"status": "same-input"})
    print(f"  run {i + 1}: {time.perf_counter() - t:.2f}s (body executed {hits['n']}x total)")

# 5) Graph-wide defaults; per-node value overrides the default ------------------
print("\n5) set_node_defaults")


def n1(state: State):
    return {"result": "n1"}


g = (
    StateGraph(State)
    .set_node_defaults(retry_policy=RetryPolicy(max_attempts=3))
    .add_node("n1", n1)
    .add_node("n2", n1, retry_policy=RetryPolicy(max_attempts=5))  # overrides
    .add_edge(START, "n1")
    .add_edge("n1", "n2")
    .add_edge("n2", END)
    .compile()
)
print("  ->", g.invoke({}))

# TASK for you: use the DEFAULT RetryPolicy() and raise, one at a time:
# ConnectionError, ValueError, TimeoutError. Predict the attempts, then run.
# (Answers: ../notes/09_task_solutions.md)
