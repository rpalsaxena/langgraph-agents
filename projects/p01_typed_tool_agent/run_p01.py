from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from p01_agent import build_agent


class Scripted(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def call(name, id, **kwargs):
    return AIMessage("", tool_calls=[{"name": name, "args": kwargs, "id": id}])


if __name__ == "__main__":
    script = [
        call("lookup_order", "c1", order_id="A100"),
        call(
            "SupportAnswer",
            "c2",
            answer="Your order has shipped",
            order_id="A100",
            needs_human=False,
        ),
    ]
    agent = build_agent(Scripted(messages=iter(script)))
    config = {"configurable": {"thread_id": "t1"}}
    result = agent.invoke({"messages": [{"role": "user", "content": "A100 kahan hai?"}]}, config)
    print(result)
