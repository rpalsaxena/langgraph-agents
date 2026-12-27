from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from p01_schemas import SupportAnswer
from p01_tools import lookup_order

SYSTEM_PROMPT = """You are a helpful customer support agent for an online store.
You have access to a tool that allows you to look up order information based on an order ID"""


def build_agent(model):
    saver = InMemorySaver(
        serde=JsonPlusSerializer(allowed_msgpack_modules=[("p01_schemas", "SupportAnswer")])
    )
    return create_agent(
        model,
        [lookup_order],
        system_prompt=SYSTEM_PROMPT,
        response_format=ToolStrategy(SupportAnswer),
        checkpointer=saver,
    )
