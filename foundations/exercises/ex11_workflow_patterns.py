"""EX11 - Paanch workflow patterns, offline (scripted "LLM" functions).

1 prompt chaining  2 parallelization  3 routing  4 orchestrator-worker
5 evaluator-optimizer. P05 ka starter: pehle yeh samjho, phir live LLM lagao.
Run: python ex11_workflow_patterns.py
"""

import operator
from typing import Annotated, Literal

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from typing_extensions import TypedDict


# 1) PROMPT CHAINING + gate: draft -> check -> (polish | END) --------------------
class Chain(TypedDict, total=False):
    topic: str
    draft: str
    final: str


def draft(s: Chain):
    return {"draft": f"{s['topic']} ka tagline" + ("!" if s["topic"] == "chai" else "")}


def gate(s: Chain) -> Literal["polish", "__end__"]:
    return END if s["draft"].endswith("!") else "polish"  # sasta code check, no LLM


def polish(s: Chain):
    return {"final": s["draft"] + " (polished)!"}


chain = (
    StateGraph(Chain)
    .add_node("draft", draft)
    .add_node("polish", polish)
    .add_edge(START, "draft")
    .add_conditional_edges("draft", gate)
    .add_edge("polish", END)
    .compile()
)
print("1 chaining     :", chain.invoke({"topic": "chai"}), "|", chain.invoke({"topic": "coffee"}))


# 2) PARALLELIZATION: fixed set of checks, ek saath ------------------------------
class Review(TypedDict, total=False):
    text: str
    issues: Annotated[list[str], operator.add]
    verdict: str


review = (
    StateGraph(Review)
    .add_node("grammar", lambda s: {"issues": ["grammar"] if "is are" in s["text"] else []})
    .add_node("safety", lambda s: {"issues": ["pii"] if "@" in s["text"] else []})
    .add_node(
        "combine",
        lambda s: {"verdict": "fix: " + ", ".join(sorted(s["issues"])) if s["issues"] else "ok"},
    )
    .add_edge(START, "grammar")
    .add_edge(START, "safety")
    .add_edge(["grammar", "safety"], "combine")
    .add_edge("combine", END)
    .compile()
)
print("2 parallel     :", review.invoke({"text": "this is are a@b.com"})["verdict"])


# 3) ROUTING: classify, phir specialist -------------------------------------------
class Route(TypedDict, total=False):
    query: str
    kind: str
    answer: str


def classify(s: Route):  # live version: llm.with_structured_output(RouteSchema)
    return {"kind": "billing" if "refund" in s["query"] else "tech"}


routing = (
    StateGraph(Route)
    .add_node("classify", classify)
    .add_node("billing", lambda s: {"answer": "billing team ne dekha"})
    .add_node("tech", lambda s: {"answer": "tech team ne dekha"})
    .add_edge(START, "classify")
    .add_conditional_edges("classify", lambda s: s["kind"], ["billing", "tech"])
    .add_edge("billing", END)
    .add_edge("tech", END)
    .compile()
)
print("3 routing      :", routing.invoke({"query": "refund chahiye"})["answer"])


# 4) ORCHESTRATOR-WORKER: kitne workers, yeh runtime pe pata chalta hai ------------
class Report(TypedDict, total=False):
    topic: str
    sections: list[str]
    done: Annotated[list[str], operator.add]
    report: str


orchestrator = (
    StateGraph(Report)
    .add_node(
        "plan", lambda s: {"sections": [f"{s['topic']}-{x}" for x in ("intro", "body", "end")]}
    )
    .add_node("write", lambda s: {"done": [f"[{s['section']}]"]})
    .add_node("synthesize", lambda s: {"report": " ".join(s["done"])})
    .add_edge(START, "plan")
    .add_conditional_edges(
        "plan", lambda s: [Send("write", {"section": x}) for x in s["sections"]], ["write"]
    )
    .add_edge("write", "synthesize")
    .add_edge("synthesize", END)
    .compile()
)
print("4 orchestrator :", orchestrator.invoke({"topic": "AI"})["report"])


# 5) EVALUATOR-OPTIMIZER: generate -> grade -> feedback loop + attempt cap ---------
class Joke(TypedDict, total=False):
    joke: str
    feedback: str
    attempts: int


def generate(s: Joke):
    n = s.get("attempts", 0) + 1
    return {
        "joke": f"joke v{n}" + (f" ({s['feedback']})" if s.get("feedback") else ""),
        "attempts": n,
    }


def grade(s: Joke):
    return {"feedback": "" if s["attempts"] >= 3 else "aur funny banao"}


def again(s: Joke) -> Literal["generate", "__end__"]:
    return "generate" if s["feedback"] and s["attempts"] < 5 else END  # cap ZAROORI hai


evaluator = (
    StateGraph(Joke)
    .add_node("generate", generate)
    .add_node("grade", grade)
    .add_edge(START, "generate")
    .add_edge("generate", "grade")
    .add_conditional_edges("grade", again)
    .compile()
)
print("5 evaluator    :", evaluator.invoke({}))

# TASK for you: grade() ko hamesha feedback dene do (kabhi pass nahi). Loop kahan
# rukega? Ab attempts cap hatao - kya hoga? (Answers: ../notes/09_task_solutions.md)
