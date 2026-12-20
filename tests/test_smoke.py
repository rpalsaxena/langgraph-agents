def test_langgraph_imports():
    from langgraph.graph import END, START, StateGraph

    assert StateGraph and START and END


def test_hello_graph_runs():
    from typing import TypedDict

    from langgraph.graph import END, START, StateGraph

    class S(TypedDict):
        x: int

    g = StateGraph(S)
    g.add_node("inc", lambda s: {"x": s["x"] + 1})
    g.add_edge(START, "inc")
    g.add_edge("inc", END)
    assert g.compile().invoke({"x": 1}) == {"x": 2}
