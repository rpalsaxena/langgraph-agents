# 03 - Graph Core: State, Nodes, Edges

## Bada Picture
LangGraph mein har workflow teen cheezon se banta hai. State, yaani shared data. Nodes, yaani kaam. Edges, yaani agla kaun. State ko sabse dhyan se samjho, kyunki shuru ke zyada tar bugs wahin milte hain.

## Dhaba analogy
- **State = order slip.** Sab cooks wahi slip padhte hain.
- **Node = cook.** Slip padhta hai, kaam karta hai, aur sirf apna update deta hai.
- **Edge = slip agle kis cook ko jaayegi.**
- **Reducer = slip par likhne ka rule.** Purana kaat kar likhna hai, ya neeche jodna hai?
- **Super-step = ek round.** Round mein jitne cooks ko slip mili, sab saath kaam karte hain. Round khatam hone par updates lagte hain.

## Pehla graph

```python
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END


class Order(TypedDict, total=False):
    dish: str
    price: int
    bill: str


def set_price(state: Order):
    return {"price": {"dosa": 80, "chai": 20}[state["dish"]]}  # sirf apna update


def make_bill(state: Order):
    return {"bill": f"{state['dish']} = Rs {state['price']}"}


graph = (
    StateGraph(Order)
    .add_node("set_price", set_price)
    .add_node("make_bill", make_bill)
    .add_edge(START, "set_price")
    .add_edge("set_price", "make_bill")
    .add_edge("make_bill", END)
    .compile()
)
assert graph.invoke({"dish": "dosa"})["bill"] == "dosa = Rs 80"
```

`compile()` bhoole toh `AttributeError: 'StateGraph' object has no attribute 'invoke'`. Compile check karta hai ki START hai aur edges asli nodes par jaate hain. Jis node tak koi edge nahi jaati, uski warning **nahi** milti.

> Quick recap: node poori slip wapas nahi deta, sirf jo badla woh deta hai.

## State ko seedha mat badlo
`state["x"] = "naya"` likhoge toh error nahi aayega. Bas update **chupchaap gayab** ho jaayega. Humne test kiya: agle node ko purani value hi dikhi. Hamesha `return {"x": "naya"}` karo.

## Reducers: likhne ka rule
Reducer ek function hai: `naya = reducer(purana, update)`. Har key ka apna rule hota hai.

```python
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START


class S(TypedDict):
    status: str  # rule nahi = kaat kar likho
    items: Annotated[list[str], operator.add]  # rule = neeche jodo


g = (
    StateGraph(S)
    .add_node("cook", lambda s: {"status": "ready", "items": ["chai"]})
    .add_edge(START, "cook")
    .compile()
)

assert g.invoke({"status": "new", "items": ["dosa"]}) == {
    "status": "ready",
    "items": ["dosa", "chai"],
}
```

| Rule | Kya karta hai | Kab |
|---|---|---|
| Kuch nahi | Overwrite | Status, current value |
| `operator.add` | List jodta hai | Logs, parallel results |
| `add_messages` | Jodta hai, par same `id` ho toh replace karta hai | Chat history |
| Apna function | Jo chaho | Dedupe, max, merge |

`add_messages` ko WhatsApp ke edit feature ki tarah yaad rakho. Naya message neeche aata hai, edit kiya hua apni jagah badalta hai. `MessagesState` mein yeh pehle se laga hota hai.

### Trap 1: khaali list se clear nahi hota
`operator.add` ke saath `{"errors": []}` ka matlab hai "kuch nahi jodo", "saaf karo" nahi. Saaf karne ke liye `{"errors": Overwrite([])}` do. Ek round mein ek hi node kisi key ko `Overwrite` kar sakta hai.

### Trap 2: do cooks, ek hi khaana slip ka
Do parallel nodes bina reducer wali same key par likhein toh:
`InvalidUpdateError: At key 'x': Can receive only one value per step. Use an Annotated key...`
LangGraph andaaza nahi lagata ki kiski baat maane. Reducer do, ya alag keys do.

> Quick recap: jis key par do log saath likhenge, uspar reducer chahiye.

## Schema: TypedDict, dataclass ya Pydantic?
- **TypedDict**: default choice, fast.
- **dataclass**: jab default values chahiye.
- **Pydantic**: input validation chahiye toh. Par sirf pehle node ka input validate hota hai, aur graph ka output dict hi hota hai, Pydantic object nahi.

## Input, output aur private state
Customer ko sirf bill dikhna chahiye, kitchen ke notes nahi.

```py
StateGraph(Overall, input_schema=In, output_schema=Out)  # invoke sirf Out deta hai
```

**Trap 3:** `stream_mode="values"` poori state dikhata hai, private keys bhi (`ex03`). Sirf kuch keys bhejni hon toh `output_keys=[...]` do. Secrets state mein rakho hi mat.

Streaming ke do basic modes: `values` matlab har round ke baad poori slip ki photo. `updates` matlab kis node ne kya likha.

## Nodes ki andar ki baat
Node ko teen cheezein mil sakti hain: `state`, `config` aur `runtime`.

`runtime.context` un cheezon ke liye hai jo slip par nahi honi chahiye, jaise DB handle ya model ka naam:

```python
from dataclasses import dataclass
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START
from langgraph.runtime import Runtime


class S(TypedDict, total=False):
    out: str


@dataclass
class Ctx:
    lang: str = "en"


def greet(state: S, runtime: Runtime[Ctx]):
    return {"out": "Namaste" if runtime.context.lang == "hi" else "Hello"}


g = StateGraph(S, context_schema=Ctx).add_node("greet", greet).add_edge(START, "greet").compile()
assert g.invoke({}, context=Ctx(lang="hi"))["out"] == "Namaste"
```

**Node dobara shuru se chal sakta hai.** Checkpointer ho toh photo (checkpoint) round ke baad khinchti hai, cook ke kaam ke beech mein nahi. Retry ya resume par node pehli line se chalta hai. Email bhejne ke baad crash hua, toh email do baar jaa sakta hai. Ilaaj note 05 mein hai.

### Kitna bada node banayein?

| Kaam | Banao |
|---|---|
| Chhota, dobara chalne mein dikkat nahi | Node ke andar simple function |
| Mehenga ya side effect, resume par repeat na ho | `@task` |
| Uske baad raasta badal sakta hai, ya pause/retry alag chahiye | Alag node |
| Apni state aur routing hai, ya kai jagah reuse hoga | Subgraph |

## Edges
- `add_edge("a", "b")`: hamesha b.
- `add_conditional_edges("a", fn, ["b", "c"])`: `fn` state dekh kar batata hai.
- Ek node se do edges nikle toh dono **parallel** chalte hain. Yeh "ya" nahi, "aur" hai.

## Graph dekho
`print(graph.get_graph().draw_mermaid())` ka output kisi Mermaid viewer mein paste karo. Dotted line matlab conditional. Debug karte waqt sabse pehle yeh karo.

## Remember Karo
- Return updates, mutate nahi.
- Parallel likhna ho toh reducer.
- `Overwrite([])` se clear, `[]` se nahi.
- `values` stream private state bhi dikhata hai.
- Node dobara chal sakta hai.

## Khud ko test karo
1. `items: Annotated[list, operator.add]`, input `["a"]`, node ne `{"items": ["b"]}` diya. Result?
2. Node ne `state["count"] += 1; return {}` kiya. Agle node ko kya dikhega?
3. Chat history mein `operator.add` ki jagah `add_messages` kyun?

<details><summary>Answers</summary>

1. `["a", "b"]`.
2. Purana count. Mutation save nahi hota.
3. Same id wale message ko update kar sakta hai, aur `{"role": ..., "content": ...}` dict bhi samajhta hai.
</details>
