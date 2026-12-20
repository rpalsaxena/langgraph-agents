"""EX04 - Control flow: parallel, defer, conditional edges, loops, recursion.

Concepts: fan-out/fan-in, defer=True, list-form edges, add_conditional_edges,
cycles, recursion_limit, GraphRecursionError, RemainingSteps.
Run: python ex04_control_flow.py
"""

import operator
from typing import Annotated, Literal

from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph
from langgraph.managed.is_last_step import RemainingSteps
from typing_extensions import TypedDict


class State(TypedDict):
    aggregate: Annotated[list, operator.add]


def mk(name: str):
    def fn(state: State):
        print(f"  {name} sees {state['aggregate']}")
        return {"aggregate": [name.upper()]}

    fn.__name__ = name
    return fn


a, b, b_2, c, d = (mk(n) for n in ["a", "b", "b_2", "c", "d"])

# 1) Parallel fan-out / fan-in: b and c share ONE super-step -----------------
print("1) parallel")
g = StateGraph(State)
for n in (a, b, c, d):
    g.add_node(n)
g.add_edge(START, "a").add_edge("a", "b").add_edge("a", "c")
g.add_edge("b", "d").add_edge("c", "d").add_edge("d", END)
print("  ->", g.compile().invoke({"aggregate": []}))

# 2) Unequal branch lengths: without defer, d runs more than once ------------
print("\n2a) unequal branches, plain edges (d fires twice!)")
g = StateGraph(State)
for n in (a, b, b_2, c, d):
    g.add_node(n)
g.add_edge(START, "a").add_edge("a", "b").add_edge("a", "c")
g.add_edge("b", "b_2").add_edge("b_2", "d").add_edge("c", "d").add_edge("d", END)
print("  ->", g.compile().invoke({"aggregate": []}))

print("\n2b) same graph, d deferred (fires once, after all branches)")
g = StateGraph(State)
for n in (a, b, b_2, c):
    g.add_node(n)
g.add_node(d, defer=True)
g.add_edge(START, "a").add_edge("a", "b").add_edge("a", "c")
g.add_edge("b", "b_2").add_edge("b_2", "d").add_edge("c", "d").add_edge("d", END)
print("  ->", g.compile().invoke({"aggregate": []}))

# 3) Conditional edge ---------------------------------------------------------
print("\n3) conditional branching")


class CState(TypedDict):
    aggregate: Annotated[list, operator.add]
    which: str


def ca(state: CState):
    return {"aggregate": ["A"], "which": "c"}


def cb(state: CState):
    return {"aggregate": ["B"]}


def cc(state: CState):
    return {"aggregate": ["C"]}


def pick(state: CState) -> Literal["cb", "cc"]:
    return "cb" if state["which"] == "b" else "cc"


g = StateGraph(CState)
g.add_node("ca", ca).add_node("cb", cb).add_node("cc", cc)
g.add_edge(START, "ca").add_conditional_edges("ca", pick)
g.add_edge("cb", END).add_edge("cc", END)
print("  ->", g.compile().invoke({"aggregate": []}))

# 4) Loop with a termination condition ---------------------------------------
print("\n4) loop")


def la(state: State):
    return {"aggregate": ["A"]}


def lb(state: State):
    return {"aggregate": ["B"]}


def route(state: State) -> Literal["lb", "__end__"]:
    return "lb" if len(state["aggregate"]) < 7 else END


g = StateGraph(State).add_node("la", la).add_node("lb", lb)
g.add_edge(START, "la").add_conditional_edges("la", route).add_edge("lb", "la")
loop = g.compile()
print("  ->", loop.invoke({"aggregate": []}))

# 5) Reactive: recursion limit -> GraphRecursionError --------------------------
print("\n5) reactive recursion limit")
try:
    loop.invoke({"aggregate": []}, {"recursion_limit": 4})
except GraphRecursionError as e:
    print("  caught GraphRecursionError:", str(e)[:70], "...")


# 6) Proactive: RemainingSteps ------------------------------------------------
print("\n6) proactive RemainingSteps")


class RState(TypedDict):
    messages: Annotated[list, operator.add]
    remaining_steps: RemainingSteps


def think(state: RState):
    return {"messages": [f"thinking (remaining={state['remaining_steps']})"]}


def wrap_up(state: RState):
    return {"messages": ["limit near -> best-effort answer"]}


def decide(state: RState) -> Literal["think", "wrap_up"]:
    return "wrap_up" if state["remaining_steps"] <= 2 else "think"


g = StateGraph(RState).add_node("think", think).add_node("wrap_up", wrap_up)
g.add_edge(START, "think").add_conditional_edges("think", decide).add_edge("wrap_up", END)
out = g.compile().invoke({"messages": []}, {"recursion_limit": 6})
print("  ->", out["messages"])

# TASK for you: set max_concurrency=1 in the config of experiment 1. Does the
# result change? Does ORDER of "B"/"C" in aggregate stay guaranteed? (It is not.)
