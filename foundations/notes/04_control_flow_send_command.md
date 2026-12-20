# 04 - Control Flow: branch, loop, Send, Command

## Bada Picture
Ab slip ko ghumana seekhte hain: seedha, baant kar, shart par, baar-baar. Zyada tar graphs ko sirf edges aur conditional edges chahiye. `Send` aur `Command` special cases ke liye hain.

## Ek nazar mein chunav

| Zaroorat | Use karo | Dhaba example |
|---|---|---|
| Agla step fixed | `add_edge` | Dosa ke baad bill |
| State dekh kar raasta | Conditional edge | Veg ya non-veg counter |
| Fixed cheezein ek saath | Ek node se kai edges | Sambar aur chutney saath |
| Kitni cheezein, pehle se pata nahi | `Send` | Slip par jitne items, utne cooks |
| Update bhi, route bhi | `Command` | "Khatam" likho aur manager ko bhejo |
| Sabka intezaar | `defer=True` | Poora order ready, tab serve |

## Parallel: baanto aur jodo

```python
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END


class T(TypedDict):
    ready: Annotated[list[str], operator.add]


g = (
    StateGraph(T)
    .add_node("sambar", lambda s: {"ready": ["sambar"]})
    .add_node("chutney", lambda s: {"ready": ["chutney"]})
    .add_node("serve", lambda s: {"ready": [f"serve({len(s['ready'])})"]})
    .add_edge(START, "sambar")
    .add_edge(START, "chutney")
    .add_edge("sambar", "serve")
    .add_edge("chutney", "serve")
    .add_edge("serve", END)
    .compile()
)
assert g.invoke({"ready": []})["ready"][-1] == "serve(2)"
```

Parallel updates ke order par bharosa mat karo. Round **all-or-nothing** hai: ek branch fail hui toh us round ka koi update nahi lagta. Ek saath kitne chalein, uske liye config mein `{"max_concurrency": 5}`.

### Trap: waiter do baar serve kar gaya
Ek branch lambi ho (`b` phir `b_2`) aur doosri chhoti (`c`), toh `d` **do baar** chalta hai (`ex04`). Pehle `c` pahunchta hai, phir `b_2`. Do ilaaj hain:
- `add_node("d", d, defer=True)`: jab sab pending kaam khatam ho, tab ek baar.
- `add_edge(["b_2", "c"], "d")`: dono ke baad ek baar. **Par** agar conditional ki wajah se ek branch chali hi nahi, toh `d` kabhi nahi chalega, aur error bhi nahi aayega.

Optional branches hain toh `defer=True` lo.

## Loop: bahar nikalne ka raasta pehle socho

```python
from typing import Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END


class L(TypedDict):
    spice: int


def taste(s: L) -> Literal["add_masala", "__end__"]:
    return END if s["spice"] >= 3 else "add_masala"


g = (
    StateGraph(L)
    .add_node("add_masala", lambda s: {"spice": s["spice"] + 1})
    .add_edge(START, "add_masala")
    .add_conditional_edges("add_masala", taste)
    .compile()
)
assert g.invoke({"spice": 0}) == {"spice": 3}
```

Suraksha ki teen layers rakho:
1. **Business condition**: "theek ho gaya".
2. **State mein apna counter**: "5 try ke baad bas".
3. **`recursion_limit`**: aakhri fuse. Cross hua toh `GraphRecursionError`.

Default limit 10,007 rounds hai. LLM loop mein itne rounds ka bill bahut mehenga padega, isliye khud chhota set karo: `graph.invoke(inp, {"recursion_limit": 25})`.

**Trap:** yeh `configurable` ke **andar** daala toh chupchaap ignore hota hai. Humne limit 2 di, graph 6 rounds chala. Top-level par rakho.

Limit aane se pehle izzat se nikalna ho toh state mein `remaining_steps: RemainingSteps` rakho aur 2 bache toh wrap-up node par bhejo (`ex04`).

## Send: jitne items, utne workers
Normal parallel mein branches code likhte waqt fix hoti hain. Agar 3 documents aaye ya 300, pehle se pata nahi, toh `Send`.

```python
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send


class Order(TypedDict, total=False):
    items: list[str]
    cooked: Annotated[list[str], operator.add]


def split(s: Order):
    return [Send("cook", {"item": i}) for i in s["items"]]  # har cook ko apni chit


g = (
    StateGraph(Order)
    .add_node("cook", lambda chit: {"cooked": [chit["item"] + " ready"]})
    .add_conditional_edges(START, split, ["cook"])
    .add_edge("cook", END)
    .compile()
)
assert sorted(g.invoke({"items": ["dosa", "chai"]})["cooked"]) == ["chai ready", "dosa ready"]
```

Worker ko poori state **nahi** milti, sirf uski chit milti hai. Jo chahiye, chit mein daalo. Results jodne ke liye reducer zaroori hai.

## Command: likho bhi, bhejo bhi

```python
from typing import Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command


class R(TypedDict, total=False):
    amount: int
    status: str


def check(s: R) -> Command[Literal["manager", "pay"]]:
    if s["amount"] > 5000:
        return Command(update={"status": "needs_approval"}, goto="manager")
    return Command(update={"status": "auto"}, goto="pay")


g = (
    StateGraph(R)
    .add_node("check", check)
    .add_node("manager", lambda s: {"status": s["status"] + ">manager"})
    .add_node("pay", lambda s: {"status": s["status"] + ">paid"})
    .add_edge(START, "check")
    .add_edge("manager", END)
    .add_edge("pay", END)
    .compile()
)
assert g.invoke({"amount": 9000})["status"] == "needs_approval>manager"
assert g.invoke({"amount": 100})["status"] == "auto>paid"
```

Sirf route karna ho toh conditional edge behtar hai. `Literal[...]` likho, taaki diagram sahi bane.

**Trap 1: Command + static edge.** `Command` purani edge ko cancel nahi karta, dono chalte hain. Ek node se ya toh static edge, ya dynamic routing.

**Trap 2: nayi baat `Command(update=...)` se bhejna.** Khatam ho chuke thread par yeh update toh jod deta hai, par **koi node nahi chalta**. Nayi baat ke liye plain dict bhejo. Input mein `Command(resume=...)` hi use karo, interrupt ke baad.

## Graph design ke 5 steps (docs ke email agent se)
1. Kaam ko steps mein todo, kaagaz par.
2. Har step ka type likho: LLM, data, action, ya human.
3. State design karo. Jo baad mein chahiye woh rakho. Jo nikala ja sakta hai woh mat rakho. Raw data rakho, banaya hua prompt nahi.
4. Nodes likho, errors soch kar.
5. Edges jodo.

| Error | Kaun theek karega | Kaise |
|---|---|---|
| Network gaya | System | Retry |
| Galat JSON, tool fail | LLM | Error state mein daal kar wapas bhejo |
| Order number nahi diya | User | `interrupt()` |
| Retry ke baad bhi fail | Developer | `error_handler` |
| Code bug | Developer | Crash hone do, chhupao mat |

## Async
Nodes `async def` banao aur `await graph.ainvoke(...)` ya `astream` use karo. LLM aur API calls intezaar wale kaam hain, wahan fayda hota hai.

## Remember Karo
- Fixed parallel ke liye edges, unknown count ke liye `Send`.
- Update aur route saath chahiye toh `Command`.
- Uneven branches par `defer=True`.
- Har loop ka exit, counter aur limit.

## Khud ko test karo
1. User ne N PDFs upload kiye, sabka summary chahiye. Kya use karoge?
2. `add_edge(["b","c"], "d")` hai par router ne sirf `b` chuna. Kya hoga?
3. `recursion_limit` set kiya par graph rukta nahi. Pehla shak?

<details><summary>Answers</summary>

1. `Send`, plus summaries key par reducer.
2. `d` kabhi nahi chalega, error bhi nahi aayega.
3. Woh `configurable` ke andar rakha hai.
</details>
