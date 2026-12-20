"""EX10 - LIVE: LangChain 1.x models, tools, create_agent, structured output.

Needs a provider key. Default model is Anthropic; override with MODEL, e.g.
    set MODEL=openai:gpt-5.4-mini      (and OPENAI_API_KEY)
    set MODEL=anthropic:claude-sonnet-4-6   (and ANTHROPIC_API_KEY)
Model ids move fast - check the provider docs if a name is rejected.

    python ex10_live_create_agent.py --dry   # builds everything, makes NO API call
    python ex10_live_create_agent.py         # live run

Concepts: init_chat_model, invoke/stream/batch, @tool (docstring + type hints
become the schema), create_agent(model, tools, system_prompt, checkpointer,
response_format), thread_id for memory, result["structured_response"].
"""

import os
import sys
import uuid

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel, Field

load_dotenv()  # reads a .env in the CURRENT folder if you create one; never commit it
DRY = "--dry" in sys.argv
MODEL = os.getenv("MODEL", "anthropic:claude-sonnet-4-6")
if DRY:
    os.environ.setdefault("ANTHROPIC_API_KEY", "dummy-for-dry-run")
    os.environ.setdefault("OPENAI_API_KEY", "dummy-for-dry-run")


# ---- 1) standalone chat model ------------------------------------------------
model = init_chat_model(MODEL)  # "provider:model" string
print("model class:", type(model).__name__)
if not DRY:
    print("invoke :", model.invoke("Say hi in 5 words.").text)
    print("stream :", end=" ")
    for chunk in model.stream("Count 1 to 5, comma separated."):
        print(chunk.text, end="|", flush=True)
    print()
    print("batch  :", [r.text for r in model.batch(["2+2?", "capital of France?"])])


# ---- 2) tools: docstring = description, type hints = input schema -------------
@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return f"It is always sunny in {city}."  # stub; real tool would call an API


print("tool   :", get_weather.name, get_weather.args)


# ---- 3) agent with memory + structured output --------------------------------
class WeatherReport(BaseModel):
    city: str = Field(description="City asked about")
    summary: str = Field(description="One-line summary")


agent = create_agent(
    model=MODEL,
    tools=[get_weather],
    system_prompt="You are a concise weather assistant. Use the tool.",
    checkpointer=InMemorySaver(),  # needed for memory across turns
    response_format=WeatherReport,  # validated result lands in `structured_response`
)
print("agent  :", type(agent).__name__, "(a compiled LangGraph graph)")
print(agent.get_graph().draw_mermaid()[:400], "...")

if not DRY:
    cfg = {"configurable": {"thread_id": str(uuid.uuid4())}}
    r1 = agent.invoke({"messages": [{"role": "user", "content": "Weather in Paris?"}]}, cfg)
    print("structured:", r1["structured_response"])
    for m in r1["messages"]:
        m.pretty_print()
    # same thread_id -> the agent remembers Paris
    r2 = agent.invoke(
        {"messages": [{"role": "user", "content": "And is that city usually rainy?"}]}, cfg
    )
    print("follow-up:", r2["messages"][-1].text)

# TASK for you: (1) print r1["messages"] types in order and map them to the
# agent loop. (2) call agent.invoke with a NEW thread_id and the same follow-up.
# What changes? (3) switch MODEL to a second provider with no other code change.
