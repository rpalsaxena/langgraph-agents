# 06 - Functional API aur Pregel: andar kya chalta hai

## Bada Picture
Graph banana zaroori nahi. Normal Python function ko bhi LangGraph ki taakat mil sakti hai, jaise pause, resume aur memory. Aur dono tareekon ke neeche ek hi engine hai: Pregel.

## Functional API: do decorators
- `@entrypoint`: poori recipe.
- `@task`: recipe ka ek step, jiska result save hota hai.

```python
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.func import entrypoint, task
from langgraph.types import Command, interrupt

llm_calls = []


@task
def write_post(topic: str) -> str:
    llm_calls.append(topic)  # maan lo yeh mehenga LLM call hai
    return f"{topic} par post"


@entrypoint(checkpointer=InMemorySaver())
def workflow(topic: str) -> str:
    post = write_post(topic).result()  # task future deta hai, .result() se value
    ok = interrupt({"post": post, "sawaal": "Publish karein?"})
    return post + (" PUBLISHED" if ok else " REJECTED")


cfg = {"configurable": {"thread_id": "1"}}
paused = workflow.invoke("AI", cfg)
assert "__interrupt__" in paused  # yahan ruk gaya
assert workflow.invoke(Command(resume=True), cfg) == "AI par post PUBLISHED"
assert len(llm_calls) == 1  # LLM dobara nahi chala
```

## Sabse important: resume matlab replay
Video game socho. Resume karne par tum ussi pixel par nahi aate. Level **shuru se** chalta hai, par jo coins (tasks) le chuke ho woh pehle se count hote hain.

`ex07` ka proof: entrypoint 2 baar chala, task sirf 1 baar.

Isliye teen rules:
1. **Side effect task ke andar.** Bahar likha email resume par dobara jaayega.
2. **Random aur time task ke andar.** Warna resume par value badal jaayegi, aur `if` doosre raaste ja sakta hai.
3. **Task simple data return kare.** Dict, list, string. Custom object diya toh `TypeError: Type is not msgpack serializable`.

Kai `interrupt()` hon toh resume values **order** se match hoti hain. Order badla toh galat jawab galat sawaal ko mil sakta hai.

Graph API mein yahi rule **node** par lagta hai: resume par poora graph nahi, sirf ruka hua node shuru se chalta hai.

### previous: pichli baar kya hua tha

```python
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.func import entrypoint


@entrypoint(checkpointer=InMemorySaver())
def piggy_bank(amount: int, *, previous: int | None = None) -> int:
    return (previous or 0) + amount


cfg = {"configurable": {"thread_id": "gullak"}}
assert [piggy_bank.invoke(5, cfg) for _ in range(3)] == [5, 10, 15]
```

### Parallel tasks
Task call karte hi kaam shuru ho jaata hai. Isliye pehle sab call karo, phir results lo:

```py
futures = [fetch(u) for u in urls]  # sab shuru
results = [f.result() for f in futures]  # ab intezaar
```

## Graph API ya Functional API?

| | Graph API | Functional API |
|---|---|---|
| Likhne ka style | Nodes aur edges | Normal `if`, `for` |
| State | Shared slip | Local variables |
| Docs ki salah | Naye agents aur workflows | Doosre framework ka existing agent |

Is course mein Graph API default hai. `@task` ko Graph node ke andar bhi use kar sakte ho.

## Pregel: neeche ka engine
Naam Google ke ek graph algorithm se aaya hai. Har round mein teen kaam:
1. **Plan**: kis cook ki slip badli? Unhe bulao.
2. **Execute**: sab parallel kaam karein. Ek doosre ka update is round mein **nahi** dikhta.
3. **Update**: round khatam, sabke updates slip par lagao.

Isi se samajh aata hai ki parallel nodes ek doosre ka output kyun nahi dekhte, aur bina reducer do writes par error kyun aata hai.

State ki har key andar ek **channel** hai:

| Channel | Matlab |
|---|---|
| `LastValue` | `status: str`, default overwrite |
| `BinaryOperatorAggregate` | `Annotated[list, operator.add]` |
| `EphemeralValue` | Agle round tak, phir saaf |
| `UntrackedValue` | Run mein rahe, par checkpoint mein save na ho |
| `Topic` | Kai values ki pub/sub queue |
| `DeltaChannel` (beta) | Sirf badlav save karta hai, bahut lambi chats ke liye |

`DeltaChannel` ka abhi bas naam yaad rakho. Ek baar use kiya toh us thread ko 1.2 se purane LangGraph par wapas nahi le ja sakte.

## Remember Karo
- Resume matlab replay, pause button nahi.
- Side effects, time, random: sab `@task` mein.
- Task ka output simple data ho.
- Ek round mein parallel nodes ek doosre ko nahi dekhte.

## Khud ko test karo
1. `datetime.now()` entrypoint mein seedha likha hai. Kab problem hogi?
2. Parallel node `b` ko `c` ka output chahiye. Kya karoge?

<details><summary>Answers</summary>

1. Interrupt ke baad resume par naya time aayega, aur branch badal sakti hai. Task mein daalo.
2. `b` ko agle round mein rakho, yaani `c -> b` edge.
</details>
