"""EX08 - Subgraphs: two communication patterns + Command.PARENT.

Concepts: add compiled subgraph directly as a node (shared keys) vs call a
subgraph inside a wrapper node (different schemas), subgraph persistence modes.
Run: python ex08_subgraphs.py
"""

import operator
from typing import Annotated

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from typing_extensions import TypedDict


# Pattern A: SHARED keys -> pass the compiled subgraph straight to add_node ----
# A1 (CLEAN): shared key with NO reducer (overwrite semantics) -----------------
class SharedPlain(TypedDict):
    trail: str


def sub_step_plain(state: SharedPlain):
    return {"trail": state["trail"] + ">sub"}


sub_plain = (
    StateGraph(SharedPlain)
    .add_node("sub_step", sub_step_plain)
    .add_edge(START, "sub_step")
    .compile()
)
parent_a1 = (
    StateGraph(SharedPlain)
    .add_node("pre", lambda s: {"trail": s["trail"] + ">pre"})
    .add_node("sub", sub_plain)  # <- subgraph IS the node
    .add_node("post", lambda s: {"trail": s["trail"] + ">post"})
    .add_edge(START, "pre")
    .add_edge("pre", "sub")
    .add_edge("sub", "post")
    .add_edge("post", END)
    .compile()
)
print("A1 shared, no reducer :", parent_a1.invoke({"trail": "start"}))


# A2 (TRAP): shared key WITH an appending reducer double-counts ------------------
# The subgraph receives the parent's whole list as input, appends its own item,
# and returns the whole list as its output; the parent's reducer then appends
# that returned list to the list it already had.
class SharedList(TypedDict):
    log: Annotated[list[str], operator.add]


sub_list = (
    StateGraph(SharedList)
    .add_node("sub_step", lambda s: {"log": ["sub"]})
    .add_edge(START, "sub_step")
    .compile()
)
parent_a2 = (
    StateGraph(SharedList)
    .add_node("pre", lambda s: {"log": ["pre"]})
    .add_node("sub", sub_list)
    .add_node("post", lambda s: {"log": ["post"]})
    .add_edge(START, "pre")
    .add_edge("pre", "sub")
    .add_edge("sub", "post")
    .add_edge("post", END)
    .compile()
)
print("A2 shared + operator.add (note duplicate 'pre'):", parent_a2.invoke({"log": []}))


# Pattern B: DIFFERENT schemas -> wrapper node maps state in and out -----------
class SubState(TypedDict):
    question: str
    answer: str


def answer(state: SubState):
    return {"answer": f"answer to: {state['question']}"}


subgraph_b = StateGraph(SubState).add_node("answer", answer).add_edge(START, "answer").compile()


class ParentState(TypedDict):
    user_query: str
    reply: str


def call_sub(state: ParentState):
    out = subgraph_b.invoke({"question": state["user_query"]})  # map in
    return {"reply": out["answer"]}  # map out


parent_b = (
    StateGraph(ParentState)
    .add_node("call_sub", call_sub)
    .add_edge(START, "call_sub")
    .add_edge("call_sub", END)
    .compile()
)
print("B different     :", parent_b.invoke({"user_query": "why?"}))


# Pattern C: a subgraph node routes UP to a parent node with Command.PARENT -----
class PState(TypedDict):
    foo: Annotated[list[str], operator.add]  # reducer -> child's and parent's updates are both kept


# NOTE: annotate plain `-> Command` here. `Command[Literal["escalate"]]` would make
# the SUBGRAPH compile fail ("edge ending at unknown node"), because `escalate`
# lives in the PARENT graph.
def child(state: PState) -> Command:
    return Command(update={"foo": ["child"]}, goto="escalate", graph=Command.PARENT)


child_graph = StateGraph(PState).add_node("child", child).add_edge(START, "child").compile()


def escalate(state: PState):
    return {"foo": ["escalated-in-parent"]}


parent_c = (
    StateGraph(PState)
    .add_node("sub", child_graph)
    .add_node("escalate", escalate)
    .add_edge(START, "sub")
    .add_edge("escalate", END)
    .compile()
)
print("C Command.PARENT:", parent_c.invoke({"foo": []}))

# Subgraph streaming: subgraphs=True surfaces the inner steps ------------------
print("\nstream with subgraphs=True (namespace, update):")
for ns, chunk in parent_a1.stream({"trail": "start"}, stream_mode="updates", subgraphs=True):
    print("   ", ns, chunk)

# TASK for you: in pattern C remove the reducer on `foo`. Does it raise, or does
# something quieter happen? Then change A2 to use messages + add_messages:
# does the duplicate still appear? (Answers: ../notes/09_task_solutions.md)
