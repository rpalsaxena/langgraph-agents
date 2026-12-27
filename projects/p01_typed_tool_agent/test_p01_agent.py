from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from p01_agent import build_agent
from p01_schemas import SupportAnswer
from p01_tools import lookup_order, refund_policy


class Scripted(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def call(name, id, **args):
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": id}])


def run(script, thread_id, text):
    agent = build_agent(Scripted(messages=iter(script)))
    config = {"configurable": {"thread_id": thread_id}}
    result = agent.invoke({"messages": [{"role": "user", "content": text}]}, config)
    return agent, config, result


def test_lookup_found():
    out = lookup_order.invoke({"order_id": " a100 "})
    assert "shipped" in out


def test_lookup_not_found():
    out = lookup_order.invoke({"order_id": "zzz999"})
    assert out.startswith("NOT_FOUND")


def test_s1_structured():
    script = [
        call("lookup_order", "c1", order_id="A100"),
        call(
            "SupportAnswer",
            "c2",
            answer="A100 shipped hai.",
            order_id="A100",
            needs_human=False,
        ),
    ]
    _, _, result = run(script, "t1", "A100 kahan hai?")
    answer = result["structured_response"]
    assert isinstance(answer, SupportAnswer)
    assert answer.order_id == "A100"
    assert answer.needs_human is False


def test_not_found_needs_human():
    script = [
        call("lookup_order", "c1", order_id="zzz999"),
        call(
            "SupportAnswer",
            "c2",
            answer="Ye order nahi mila.",
            order_id=None,
            needs_human=True,
        ),
    ]
    _, _, result = run(script, "t3", "zzz999 kahan hai?")
    answer = result["structured_response"]
    assert answer.needs_human is True
    assert answer.order_id is None


def test_same_thread_keeps_history():
    script = [
        call("lookup_order", "c1", order_id="A102"),
        call("SupportAnswer", "c2", answer="Delivered.", order_id="A102", needs_human=False),
        call("lookup_order", "c3", order_id="A103"),
        call("SupportAnswer", "c4", answer="Processing.", order_id="A103", needs_human=False),
    ]
    agent = build_agent(Scripted(messages=iter(script)))
    config = {"configurable": {"thread_id": "t1"}}
    agent.invoke({"messages": [{"role": "user", "content": "A102 kahan hai?"}]}, config)
    result = agent.invoke({"messages": [{"role": "user", "content": "A103 kahan hai?"}]}, config)
    assert len(result["messages"]) == 10


def test_new_thread_forgets():
    script = [
        call("lookup_order", "c1", order_id="A102"),
        call("SupportAnswer", "c2", answer="Delivered.", order_id="A102", needs_human=False),
    ]
    _, _, result = run(script, "t2", "A102 kahan hai?")
    assert len(result["messages"]) == 5


def test_refund_boundary():
    assert refund_policy.invoke({"days_since_delivery": 30}) == "ELIGIBLE"
    assert refund_policy.invoke({"days_since_delivery": 31}) == "NOT_ELIGIBLE"
    assert refund_policy.invoke({"days_since_delivery": -5}) == "INVALID"


def test_s2_memory():
    script = [
        call("lookup_order", "c1", order_id="B200"),
        call(
            "SupportAnswer",
            "c2",
            answer="B200 delivered 10 days ago.",
            order_id="B200",
            needs_human=False,
        ),
        call("refund_policy", "c3", days_since_delivery=10),
        call(
            "SupportAnswer",
            "c4",
            answer="Refund is ELIGIBLE.",
            order_id="B200",
            needs_human=False,
        ),
    ]
    agent = build_agent(Scripted(messages=iter(script)))
    config = {"configurable": {"thread_id": "t4"}}

    agent.invoke({"messages": [{"role": "user", "content": "B200 kahan hai?"}]}, config)
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "isme refund mil sakta hai?"}]}, config
    )

    answer = result["structured_response"]
    assert answer.order_id == "B200"
    assert "ELIGIBLE" in answer.answer
