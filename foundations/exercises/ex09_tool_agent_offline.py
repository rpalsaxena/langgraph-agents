"""EX09 - The calculator agent (docs quickstart) with a SCRIPTED model.

Same graph as the official quickstart: llm_call -> (tool_node -> llm_call)* -> END.
The only change: a scripted stand-in for the LLM so it runs offline and
deterministically. Swap `fake_llm` for `model_with_tools.invoke(...)` to go live
(see ex10_live_create_agent.py).
Concepts: @tool, AIMessage.tool_calls, ToolMessage + tool_call_id, the
tool-calling loop as a graph cycle, add_messages vs operator.add.
Run: python ex09_tool_agent_offline.py
"""

import operator
from typing import Annotated, Literal

from langchain.messages import AIMessage, AnyMessage, HumanMessage, ToolMessage
from langchain.tools import tool
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


@tool
def multiply(a: int, b: int) -> int:
    """Multiply `a` and `b`."""
    return a * b


@tool
def add(a: int, b: int) -> int:
    """Add `a` and `b`."""
    return a + b


tools = [add, multiply]
tools_by_name = {t.name: t for t in tools}
print("tool schema the model would see:", add.name, "|", add.description, "|", add.args)


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    llm_calls: int


def fake_llm(messages: list[AnyMessage]) -> AIMessage:
    """Scripted policy: first ask for 3+4, then multiply by 5, then answer."""
    n_tool_msgs = sum(isinstance(m, ToolMessage) for m in messages)
    if n_tool_msgs == 0:
        return AIMessage("", tool_calls=[{"name": "add", "args": {"a": 3, "b": 4}, "id": "call_1"}])
    if n_tool_msgs == 1:
        last = messages[-1].content
        return AIMessage(
            "", tool_calls=[{"name": "multiply", "args": {"a": int(last), "b": 5}, "id": "call_2"}]
        )
    return AIMessage(f"(3 + 4) * 5 = {messages[-1].content}")


def llm_call(state: AgentState):
    return {"messages": [fake_llm(state["messages"])], "llm_calls": state.get("llm_calls", 0) + 1}


def tool_node(state: AgentState):
    results = []
    for call in state["messages"][-1].tool_calls:
        observation = tools_by_name[call["name"]].invoke(call["args"])
        results.append(ToolMessage(content=str(observation), tool_call_id=call["id"]))
    return {"messages": results}


def should_continue(state: AgentState) -> Literal["tool_node", "__end__"]:
    return "tool_node" if state["messages"][-1].tool_calls else END


agent = (
    StateGraph(AgentState)
    .add_node("llm_call", llm_call)
    .add_node("tool_node", tool_node)
    .add_edge(START, "llm_call")
    .add_conditional_edges("llm_call", should_continue, ["tool_node", END])
    .add_edge("tool_node", "llm_call")
    .compile()
)

result = agent.invoke({"messages": [HumanMessage("What is (3+4)*5?")]})
for m in result["messages"]:
    m.pretty_print()
print("\nllm_calls:", result["llm_calls"])

# TASK for you: (1) swap operator.add for add_messages - what changes when a
# node re-emits a message with the same id? (2) make `fake_llm` request an
# unknown tool name. Where does it fail, and how would you handle it
# (see docs: tools -> Error handling)?
