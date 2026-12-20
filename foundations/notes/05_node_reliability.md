# 05 - Reliability: retry, timeout, error handler, cache

## Bada Picture
Demo mein API hamesha chalti hai. Production mein nahi chalti. Yeh note usi farak ke baare mein hai.

## Story: payment wala node
Payment API kabhi-kabhi atakti hai. Pehle hum **timeout** lagate hain, taaki hamesha intezaar na karein. Phir **retry**, kyunki shayad agli baar chal jaaye. Phir bhi na chale toh **error handler**, jo customer ko sambhale. Order hamesha yahi hai: attempt, timeout, retry, aur sab khatam ho toh handler.

## 1. Retry: phone dobara milana
Phone busy hai toh dobara milao. Number galat hai toh sau baar milane se bhi nahi lagega.

```python
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START
from langgraph.types import RetryPolicy


class S(TypedDict, total=False):
    out: str


tries = []


def flaky(s: S):
    tries.append(1)
    if len(tries) < 3:
        raise ConnectionError("line busy")
    return {"out": "connected"}


g = (
    StateGraph(S)
    .add_node("call", flaky, retry_policy=RetryPolicy(max_attempts=3, initial_interval=0.01))
    .add_edge(START, "call")
    .compile()
)
assert g.invoke({}) == {"out": "connected"} and len(tries) == 3
```

Defaults: `max_attempts=3` (pehli koshish bhi ginti mein), pehla gap 0.5 second, har baar double, thoda random jitter.

| Error | Default policy retry karegi? |
|---|---|
| `ConnectionError`, aam `Exception` | Haan (chala kar dekha) |
| HTTP 5xx (`httpx`, `requests`) | Haan (source code se) |
| `NodeTimeoutError` | Haan (docs se) |
| `ValueError`, `KeyError`, `RuntimeError` | Nahi (chala kar dekha) |
| Python ka `TimeoutError`, baaki `OSError` | **Nahi** (chala kar dekha) |

Do surprises: built-in `TimeoutError` retry nahi hota, aur `httpx` ka 4xx bhi nahi, matlab HTTP 429 bhi nahi. Chahiye toh `retry_on=` mein batao. Docs ki list mein `OSError` excluded hai, par source mein `ConnectionError` ki alag se chhoot hai.

> Quick recap: temporary galti par retry, galat input par nahi.

## 2. Timeout

```py
builder.add_node("llm", async_fn, timeout=30)
builder.add_node("llm", async_fn, timeout=TimeoutPolicy(run_timeout=120, idle_timeout=30))
```

`run_timeout` ek attempt ka total time hai. `idle_timeout` matlab itni der tak koi harkat nahi. Streaming LLM ke liye idle kaam ka hai: jab tak tokens aa rahe hain, chalne do.

Sirf `async def` nodes par chalta hai. Sync node par `compile()` hi `ValueError` de deta hai.

## 3. Error handler: plan B

```py
def payment_failed(state, error: NodeError) -> Command:
    return Command(update={"status": f"fail: {error.error}"}, goto="tell_customer")


builder.add_node("pay", pay, retry_policy=RetryPolicy(), error_handler=payment_failed)
```

Saare retries khatam hone ke baad hi chalta hai. Poora example `ex06` mein.

## 4. Cache: wahi sawaal, wahi jawab

```py
builder.add_node("search", fn, cache_policy=CachePolicy(ttl=60))
graph = builder.compile(cache=InMemoryCache())  # dono jagah lagana padta hai
```

`ex06` mein pehla run 0.20 second, agla lagbhag zero. Padhne wale kaam cache karo, jaise search. Email bhejna ya payment kabhi cache mat karo, warna doosra email jaayega hi nahi.

## 5. Idempotency: lift ka button
Lift ka button das baar dabao, lift ek hi baar aati hai. Yahi idempotent hai. Node dobara chal sakta hai, isliye side effects aise hi hone chahiye.

Socho: payment ho gayi, par jawab aane se pehle network gaya. Retry hua. Customer ke do baar paise kat gaye. Ilaaj hai **idempotency key**:

```py
# Galat: har retry par nayi key, provider ko naya payment lagega
key = str(uuid4())
charge(amount, key)

# Sahi: key us data se jo pehle se state mein saved hai
charge(amount, key=f"order-{state['order_id']}")
```

Yeh tabhi kaam karta hai jab provider us key se duplicate pehchanta ho.

## 6. Sab nodes par ek saath

```py
StateGraph(State).set_node_defaults(
    retry_policy=RetryPolicy(max_attempts=3), error_handler=fallback
)
```

Kisi node par alag value do toh wahi jeetegi. Timeout, error handler aur defaults ko `langgraph>=1.2` chahiye; hamare paas 1.3.5 hai.

## Bonus: kaunsi koshish chal rahi hai?
`runtime.execution_info.node_attempt` 1 se shuru hota hai. Example: `if attempt > 1:` toh backup model use karo.

## Remember Karo
- Timeout, phir retry, phir handler.
- `max_attempts=3` matlab total teen, teen extra nahi.
- Idempotency key state se aaye, node ke andar random nahi.
- Cache sirf padhne wale kaam par.

## Khud ko test karo
1. API 400 Bad Request de rahi hai. Retry lagayein?
2. Sync node par `timeout=5` lagaya. Kya hoga?
3. Email node retry hua aur do email gaye. Kaise roko?

<details><summary>Answers</summary>

1. Nahi. Input galat hai, input theek karo.
2. `compile()` par `ValueError`. Node ko async banao.
3. State se bani stable key provider ko do, ya bhejne se pehle check karo ki ja chuka hai kya.
</details>
