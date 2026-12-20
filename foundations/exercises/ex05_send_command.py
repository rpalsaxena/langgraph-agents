"""EX05 - Send (map-reduce) and Command (update + route).

Concepts: Send, worker-private input, reducer-merged fan-in, Command(update, goto),
Command[Literal[...]] typing for rendering, Command.PARENT from a subgraph.
Run: python ex05_send_command.py
"""

import operator
from typing import Annotated, Literal

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, Send
from typing_extensions import TypedDict


# --- Send: one worker per item, count known only at runtime -------------------
class Overall(TypedDict):
    topic: str
    subjects: list[str]
    jokes: Annotated[list[str], operator.add]  # reducer merges worker outputs
    best: str


class Worker(TypedDict):  # the worker gets THIS, not the whole state
    subject: str


def plan(state: Overall):
    return {"subjects": ["lions", "elephants", "penguins"]}


def worker(state: Worker):
    return {"jokes": [f"joke about {state['subject']}"]}


def fan_out(state: Overall):
    return [Send("worker", {"subject": s}) for s in state["subjects"]]


def pick_best(state: Overall):
    return {"best": max(state["jokes"], key=len)}


g = StateGraph(Overall)
g.add_node("plan", plan).add_node("worker", worker).add_node("pick_best", pick_best)
g.add_edge(START, "plan")
g.add_conditional_edges("plan", fan_out, ["worker"])
g.add_edge("worker", "pick_best").add_edge("pick_best", END)
send_graph = g.compile()
for chunk in send_graph.stream({"topic": "animals"}, stream_mode="updates"):
    print("send   ", chunk)


# --- Command: update state AND choose next node in one return ----------------
class S(TypedDict):
    foo: str


def node_a(state: S) -> Command[Literal["node_b", "node_c"]]:
    value = "b" if len(state["foo"]) % 2 == 0 else "c"
    return Command(update={"foo": state["foo"] + value}, goto=f"node_{value}")


def node_b(state: S):
    return {"foo": state["foo"] + "-visited-b"}


def node_c(state: S):
    return {"foo": state["foo"] + "-visited-c"}


g = StateGraph(S)
g.add_node(node_a).add_node(node_b).add_node(node_c)
g.add_edge(START, "node_a")  # NO static edges out of node_a: Command routes
cmd = g.compile()
print("command", cmd.invoke({"foo": ""}), "|", cmd.invoke({"foo": "x"}))
print("rendered edges:", sorted({(e.source, e.target) for e in cmd.get_graph().edges}))

# TASK for you: add a static edge node_a -> node_b as well. Run again.
# What now runs, and why does the docs warn against mixing them?
