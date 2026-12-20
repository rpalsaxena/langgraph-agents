"""EX02 - Reducers: how updates merge into state.

Concepts: default overwrite, operator.add, custom reducer, add_messages,
Overwrite, the "empty list does not clear" trap.
Run: python ex02_reducers.py
"""

import operator
from typing import Annotated

from langchain.messages import AIMessage, AnyMessage, HumanMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Overwrite
from typing_extensions import TypedDict


def run(builder: StateGraph, inp: dict):
    return builder.compile().invoke(inp)


# 1) No reducer -> last write wins -------------------------------------------
class S1(TypedDict):
    foo: int
    bar: list[str]


def n1(state: S1):
    return {"bar": ["bye"]}  # replaces ["hi"]


b = StateGraph(S1).add_node("n1", n1).add_edge(START, "n1").add_edge("n1", END)
print("1 overwrite   :", run(b, {"foo": 1, "bar": ["hi"]}))


# 2) operator.add -> append ---------------------------------------------------
class S2(TypedDict):
    foo: int
    bar: Annotated[list[str], operator.add]


def n2(state: S2):
    return {"bar": ["bye"]}


b = StateGraph(S2).add_node("n2", n2).add_edge(START, "n2").add_edge("n2", END)
print("2 operator.add:", run(b, {"foo": 1, "bar": ["hi"]}))


# 3) custom reducer: reducer(left=current, right=update) -----------------------
def keep_unique(left: list[str], right: list[str]) -> list[str]:
    return left + [x for x in right if x not in left]


class S3(TypedDict):
    tags: Annotated[list[str], keep_unique]


def n3(state: S3):
    return {"tags": ["a", "c"]}


b = StateGraph(S3).add_node("n3", n3).add_edge(START, "n3").add_edge("n3", END)
print("3 custom      :", run(b, {"tags": ["a", "b"]}))


# 4) add_messages: appends, accepts dict shorthand, updates by ID --------------
class S4(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


def n4(state: S4):
    # Same id as the first message -> REPLACES it instead of appending.
    return {"messages": [AIMessage("edited", id=state["messages"][0].id)]}


b = StateGraph(S4).add_node("n4", n4).add_edge(START, "n4").add_edge("n4", END)
out = run(b, {"messages": [{"role": "user", "content": "hi", "id": "m1"}]})
print("4 add_messages:", [(type(m).__name__, m.content) for m in out["messages"]])
out = run(b, {"messages": [HumanMessage("x", id="m9")]})
print("  by-id update:", [(type(m).__name__, m.content) for m in out["messages"]])


# 5) THE TRAP: an empty update does not clear a merging reducer ----------------
class S5(TypedDict):
    errors: Annotated[list[str], operator.add]


def add_err(state: S5):
    return {"errors": ["bad sql"]}


def try_clear(state: S5):
    return {"errors": []}  # merged in, NOT cleared


def really_clear(state: S5):
    return {"errors": Overwrite([])}  # bypass reducer


for name, clearer in [("empty list", try_clear), ("Overwrite ", really_clear)]:
    b = (
        StateGraph(S5)
        .add_node("add_err", add_err)
        .add_node("clear", clearer)
        .add_edge(START, "add_err")
        .add_edge("add_err", "clear")
        .add_edge("clear", END)
    )
    print(f"5 clear via {name}:", run(b, {"errors": []}))

# TASK for you: two parallel nodes both write a key with NO reducer in the same
# super-step. Run it. Read the error. Fix it with a reducer.
