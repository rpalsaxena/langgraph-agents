"""EX07 - Functional API: @entrypoint, @task, interrupt + resume, replay rules.

Concepts: entrypoint, task futures (.result()), checkpointer + thread_id,
interrupt(), Command(resume=...), tasks restored (not recomputed) on resume,
`previous` short-term memory.
Run: python ex07_functional_api.py
"""

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.func import entrypoint, task
from langgraph.types import Command, interrupt

runs = {"write_essay": 0, "entry": 0}


@task
def write_essay(topic: str) -> str:
    runs["write_essay"] += 1  # side effect we do NOT want repeated on resume
    return f"An essay about topic: {topic}"


@entrypoint(checkpointer=InMemorySaver())
def workflow(topic: str) -> dict:
    runs["entry"] += 1  # entrypoint body re-runs from the top on resume
    essay = write_essay(topic).result()
    is_approved = interrupt({"essay": essay, "action": "approve/reject?"})
    return {"essay": essay, "is_approved": is_approved}


cfg = {"configurable": {"thread_id": "t1"}}

first = workflow.invoke("cat", cfg)
print("1st invoke ->", first)  # paused at interrupt
print("   counts after pause :", runs)

final = workflow.invoke(Command(resume=True), cfg)
print("resume     ->", final)
print("   counts after resume:", runs, "<- entry re-ran, task did NOT")

# --- short-term memory via `previous` ---------------------------------------
from typing import Any  # noqa: E402


@entrypoint(checkpointer=InMemorySaver())
def counter(n: int, *, previous: Any = None) -> int:
    return (previous or 0) + n


c = {"configurable": {"thread_id": "count"}}
print("\nprevious-memory:", counter.invoke(5, c), counter.invoke(5, c), counter.invoke(5, c))

# TASK for you: move the `runs["write_essay"] += 1` side effect OUT of the task
# into the entrypoint body. Resume again. What is the count now, and why does
# the docs section "Common pitfalls -> Handling side effects" warn about it?
