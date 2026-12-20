# 08 - Cheatsheet, Pitfalls aur Revision

## Dhaba dictionary (2 minute revision)

| LangGraph | Dhaba |
|---|---|
| State | Order slip |
| Node | Cook |
| Edge | Slip agle kisko |
| Reducer | Slip par likhne ka rule |
| Super-step | Ek round |
| `Send` | Har item ki alag chit |
| `Command` | Likho aur khud agle ko pakdao |
| Checkpointer | Har round ke baad slip ki photo |
| `thread_id` | Table number |
| `interrupt()` | "Manager se pooch kar aata hoon" |
| `runtime.context` | Kitchen ka notice board, slip par nahi |
| Subgraph | Tandoor section |

## Sab kuch ek graph mein
Blank file se yeh likhna aa gaya, toh foundation pakki hai.

```python
import operator
from typing import Annotated, Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command, RetryPolicy, Send


class State(TypedDict, total=False):
    docs: list[str]
    summaries: Annotated[list[str], operator.add]
    tries: int
    report: str


def fan_out(s: State):
    return [Send("summarize", {"doc": d}) for d in s["docs"]]


def summarize(chit: dict):
    return {"summaries": [chit["doc"].upper()]}


def combine(s: State):
    return {"report": " + ".join(sorted(s["summaries"])), "tries": s.get("tries", 0) + 1}


def review(s: State) -> Command[Literal["combine", "__end__"]]:
    good = s["tries"] >= 2  # asli duniya mein: LLM judge
    return Command(goto=END if good else "combine")


graph = (
    StateGraph(State)
    .add_node("summarize", summarize, retry_policy=RetryPolicy(max_attempts=3))
    .add_node("combine", combine)
    .add_node("review", review)
    .add_conditional_edges(START, fan_out, ["summarize"])
    .add_edge("summarize", "combine")
    .add_edge("combine", "review")
    .compile()
)
out = graph.invoke({"docs": ["a", "b"]}, {"recursion_limit": 25})
assert out["report"] == "A + B" and out["tries"] == 2
```

## Symptom se bug pakdo

| Yeh dikha | Wajah | Ilaaj |
|---|---|---|
| `'StateGraph' object has no attribute 'invoke'` | `compile()` bhoole | Compile karo |
| `Can receive only one value per step` | Parallel writes bina reducer, ya `Command` + static edge | Reducer, ya ek edge hatao |
| Update gayab, error nahi | State mutate ki | `return {...}` |
| List clear nahi hoti | `[]` merge hua | `Overwrite([])` |
| Join node do baar chala | Branch lengths alag | `defer=True` |
| Join node chala hi nahi | List-edge ki ek branch skip hui | `defer=True` |
| `recursion_limit` ka asar nahi | `configurable` ke andar hai | Top-level par rakho |
| Subgraph ke baad list mein duplicate | `operator.add` shared key | Wrapper se sirf naya hissa |
| Update juda par koi node nahi chala | `Command(update=...)` input diya | Plain dict bhejo |
| Email do baar gaya | Node ya entrypoint replay | Idempotency key, `@task` |
| Agent kuch yaad nahi rakhta | Checkpointer ya same `thread_id` nahi | Dono do |
| Tool error se run crash | Tool ke andar exception | `@wrap_tool_call` |
| Timeout par compile `ValueError` | Sync node | `async def` |
| `edge ending at unknown node` subgraph mein | `Command[Literal[parent_node]]` | Sirf `-> Command` |
| Private data stream mein dikha | Streaming sab channels deta hai | `output_keys`, ya bhejne se pehle filter |
| `not msgpack serializable` | Task ne custom object diya | Dict lautao |

## 7 sunehre rules
1. Pehle kaagaz par graph, phir code.
2. Node sirf update lautaye.
3. Parallel key par reducer.
4. Har loop mein exit, counter aur limit.
5. Har side effect dobara chalne layak ho.
6. User id context se, model se nahi.
7. Simple pattern pehle, agent baad mein.

## Revision plan (yaad rakhne ke liye)
Sirf dobara padhne se kam yaad rehta hai. Note band karke yaad karo.

| Kab | Kya karo | Time |
|---|---|---|
| Usi din | Note band karke 5 lines likho | 5 min |
| Din 3 | Sirf "Khud ko test karo" ke sawaal | 5 min |
| Din 7 | Ek exercise blank file se | 15 min |
| Din 21 | Upar wala "sab kuch ek graph mein" bina dekhe | 20 min |

## Final 10 (M8.2)
1. Super-step kya hai?
2. Teen reducer behaviours aur unka farak?
3. `Command` kab, conditional edge kab?
4. `Send` kyun, edges kyun nahi?
5. Resume par graph mein kya dobara chalta hai, entrypoint mein kya?
6. Default retry kaunse errors chhodta hai?
7. `compile()` kya check nahi karta?
8. `context`, `state` aur `thread_id` ka farak?
9. `create_agent` kab, `StateGraph` kab?
10. Loop rokne ke teen tareeke?

<details><summary>Answers</summary>

1. Ek round: active nodes parallel chalte hain, updates round ke ant mein lagte hain.
2. Default overwrite karta hai; `operator.add` jodta hai; `add_messages` jodta hai aur id se update karta hai.
3. Update aur route saath ho toh `Command`; sirf route ho toh conditional edge.
4. Item count runtime par pata chalta hai, aur har worker ko alag input chahiye.
5. Graph mein ruka hua node shuru se. Entrypoint poora shuru se, par completed tasks ka saved result milta hai.
6. `ValueError`, `TypeError`, `KeyError`, `RuntimeError`, built-in `TimeoutError`, zyada tar `OSError`, aur `httpx` ka 4xx. `ConnectionError` retry hota hai.
7. Aisa node jis tak koi edge nahi jaati.
8. State badalne wala data, context is run ki fixed info, `thread_id` kaunsi conversation.
9. Standard tool loop ke liye `create_agent`; custom routing, pause ya parallel ke liye `StateGraph`.
10. Business condition, apna counter, `recursion_limit`.
</details>
