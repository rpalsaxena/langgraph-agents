"""EX01 - Smallest graph: state, node, edges, compile, invoke, stream, visualize.

Concepts: StateGraph, START/END, compile(), super-steps, stream_mode="updates".
Run: python ex01_hello_graph.py
"""

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


class State(TypedDict):
    text: str


def node_a(state: State):
    # Nodes return PARTIAL updates; they never mutate `state`.
    return {"text": state["text"] + "a"}


def node_b(state: State):
    return {"text": state["text"] + "b"}


graph = (
    StateGraph(State)
    .add_node("node_a", node_a)
    .add_node("node_b", node_b)
    .add_edge(START, "node_a")
    .add_edge("node_a", "node_b")
    .add_edge("node_b", END)
    .compile()  # compile() checks structure; you must compile before invoke/stream
)

print("invoke  ->", graph.invoke({"text": ""}))

# One chunk per node per super-step: {node_name: update}
print("updates ->")
for chunk in graph.stream({"text": ""}, stream_mode="updates"):
    print("   ", chunk)

print("\nMermaid:\n" + graph.get_graph().draw_mermaid())

# TASK for you: add node_c, make node_a -> node_b AND node_a -> node_c run
# in parallel. Both write "text". What happens, and why? (See ex02/ex04.)
