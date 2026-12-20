"""EX03 - Input / output / private schemas, and the streaming leak.

Concepts: input_schema, output_schema, private channels, stream_mode="values",
output_keys. NOTE: schemas filter invoke(); they do NOT hide channels from
values-streaming.
Run: python ex03_schemas_private_state.py
"""

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


class InputState(TypedDict):
    user_input: str


class OutputState(TypedDict):
    graph_output: str


class OverallState(TypedDict):
    foo: str
    user_input: str
    graph_output: str


class PrivateState(TypedDict):
    bar: str


def node_1(state: InputState) -> OverallState:
    return {"foo": state["user_input"] + " name"}


def node_2(state: OverallState) -> PrivateState:
    return {"bar": state["foo"] + " is"}  # private channel


def node_3(state: PrivateState) -> OutputState:
    return {"graph_output": state["bar"] + " Lance"}


graph = (
    StateGraph(OverallState, input_schema=InputState, output_schema=OutputState)
    .add_node("node_1", node_1)
    .add_node("node_2", node_2)
    .add_node("node_3", node_3)
    .add_edge(START, "node_1")
    .add_edge("node_1", "node_2")
    .add_edge("node_2", "node_3")
    .add_edge("node_3", END)
    .compile()
)

print("invoke        :", graph.invoke({"user_input": "My"}))

print("\nstream values (private 'bar' LEAKS into the stream):")
for chunk in graph.stream({"user_input": "My"}, stream_mode="values", version="v2"):
    print("   ", chunk["data"])

print("\nstream values with output_keys (restricted):")
for chunk in graph.stream(
    {"user_input": "My"},
    stream_mode="values",
    output_keys=["graph_output"],
    version="v2",
):
    print("   ", chunk["data"])

# TASK for you: stream with stream_mode="updates" instead. What do you see
# per step, and why is that often the better default for UIs?
