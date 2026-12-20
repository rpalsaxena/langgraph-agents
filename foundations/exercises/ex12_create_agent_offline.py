"""EX12 - create_agent aur ToolNode, OFFLINE, scripted model ke saath.

Concepts: ToolRuntime (state/context model se chhupa hota hai), tool -> Command,
wrap_tool_call error handling, thread_id memory, ToolStrategy structured output,
ToolNode ko khud ke StateGraph mein use karna.
Run: python ex12_create_agent_offline.py
"""

from dataclasses import dataclass

from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import wrap_tool_call
from langchain.agents.structured_output import ToolStrategy
from langchain.messages import AIMessage, ToolMessage
from langchain.tools import ToolRuntime, tool
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import Command
from pydantic import BaseModel


class Scripted(GenericFakeChatModel):
    """Fake model: diye hue replies line se deta hai; tools bind karna no-op hai."""

    def bind_tools(self, tools, **kwargs):
        return self


def script(*replies):
    return Scripted(messages=iter(replies))


def call(name, id_, **args):
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": id_}])


@dataclass
class Ctx:
    user_id: str


class MyState(AgentState):
    language: str


@tool
def whoami(greeting: str, runtime: ToolRuntime[Ctx]) -> str:
    """Greet the current user."""
    return f"{greeting}, {runtime.context.user_id}"


@tool
def set_language(language: str, runtime: ToolRuntime) -> Command:
    """Save the preferred language."""
    return Command(
        update={
            "language": language,
            "messages": [ToolMessage(f"language={language}", tool_call_id=runtime.tool_call_id)],
        }
    )


@tool
def broken(x: int) -> str:
    """Always fails."""
    raise RuntimeError("API down")


print(
    "model ko dikhne wala schema:", list(whoami.tool_call_schema.model_json_schema()["properties"])
)


@wrap_tool_call
def errors_to_messages(request, handler):
    try:
        return handler(request)
    except Exception as e:
        return ToolMessage(f"Tool error: {e}", tool_call_id=request.tool_call["id"])


# 1) context + state update + memory -------------------------------------------
agent = create_agent(
    script(
        call("whoami", "1", greeting="Namaste"),
        call("set_language", "2", language="Hinglish"),
        AIMessage("ho gaya"),
        AIMessage("doosra turn"),
    ),
    tools=[whoami, set_language],
    state_schema=MyState,
    context_schema=Ctx,
    checkpointer=InMemorySaver(),
)
cfg = {"configurable": {"thread_id": "t1"}}
out = agent.invoke({"messages": [{"role": "user", "content": "hi"}]}, cfg, context=Ctx("rahul"))
print("1 messages :", [(m.type, m.content) for m in out["messages"]])
print("  language :", out["language"])
out = agent.invoke({"messages": [{"role": "user", "content": "aur?"}]}, cfg, context=Ctx("rahul"))
print("  same thread ke baad total messages:", len(out["messages"]))

# 2) tool exception: bina middleware vs middleware ke saath ----------------------
for label, mw in [("bina middleware", []), ("wrap_tool_call ", [errors_to_messages])]:
    a = create_agent(
        script(call("broken", "1", x=1), AIMessage("sorry, API down hai")),
        tools=[broken],
        middleware=mw,
    )
    try:
        r = a.invoke({"messages": [{"role": "user", "content": "go"}]})
        print(f"2 {label}:", [m.content for m in r["messages"][1:]])
    except Exception as e:
        print(f"2 {label}: run CRASH ->", type(e).__name__, e)


# 3) structured output: pehla jawab galat type ka, agent khud retry karwata hai ---
class Weather(BaseModel):
    city: str
    temp_c: int


a = create_agent(
    script(
        call("Weather", "1", city="Delhi", temp_c="garam"),
        call("Weather", "2", city="Delhi", temp_c=41),
    ),
    tools=[],
    response_format=ToolStrategy(Weather),
)
r = a.invoke({"messages": [{"role": "user", "content": "Delhi?"}]})
print(
    "3 structured:",
    repr(r["structured_response"]),
    "| tool messages:",
    sum(m.type == "tool" for m in r["messages"]),
)

# 4) ToolNode apne graph mein: galat naam / galat args / tool exception -----------
g = (
    StateGraph(MessagesState)
    .add_node("tools", ToolNode([whoami, broken]))
    .add_edge(START, "tools")
    .compile()
)
for c in (call("nope", "1"), call("broken", "2", x="abc"), call("broken", "3", x=1)):
    try:
        print(
            "4 ToolNode  :",
            g.invoke({"messages": [c]})["messages"][-1].content[:90].replace("\n", " "),
        )
    except Exception as e:
        print("4 ToolNode  : RAISED", type(e).__name__, e)

# TASK for you: section 1 mein doosre invoke ka thread_id badlo. Kitne messages
# aayenge aur kyun? (Answers: ../notes/09_task_solutions.md)
