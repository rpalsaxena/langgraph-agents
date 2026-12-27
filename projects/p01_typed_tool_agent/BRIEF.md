# P01: Typed tool agent

**Kab:** foundations task 2.8, M2 ke baad. **Time:** 45 min build (+15 min agar pehli baar `create_agent` likh rahe ho). **Type:** Build.

## Goal
Ek **order support agent** banao:
- `create_agent` se bana ho, 2 typed tools chalaye,
- `thread_id` se conversation yaad rakhe (follow-up mein order ID dobara na maangna pade),
- har turn ke end mein ek **Pydantic structured answer** de (`SupportAnswer`).

Yeh spine project (email support agent) ka pehla tukda hai. Yahi tools aur schema P06 mein wapas aayenge, isliye naming saaf rakho.

## Tum kya seekhoge
- `@tool`: type hints aur docstring hi model ko dikhne wala schema hain.
- `create_agent(model, tools, system_prompt, response_format, checkpointer)`.
- `thread_id` ke bina memory kyun nahi chalti.
- `result["structured_response"]` aur structured output ka message-trail mein kya asar hota hai.
- Fake (scripted) model se agent ko deterministic test karna.

## Pehle kya padha ho
Notes 02 aur 02a, `ex09` (haath se tool loop), `ex12` (offline `create_agent`, `ToolStrategy`), `ex10` (live).

---

## 1. Files (naam yehi rakho, taaki aage ke projects mein clash na ho)

```
projects/p01_typed_tool_agent/
├── BRIEF.md            (yeh file)
├── README.md           (tum likhoge, end mein)
├── p01_schemas.py      SupportAnswer
├── p01_tools.py        ORDERS data + lookup_order + refund_policy
├── p01_agent.py        build_agent(model) -> agent
├── run_p01.py          CLI: offline (scripted) ya live, 2-turn demo
└── test_p01_agent.py   offline tests
```

Chalane ke commands (repo root se):
```powershell
uv run python projects\p01_typed_tool_agent\run_p01.py            # offline demo
uv run python projects\p01_typed_tool_agent\run_p01.py --live     # asli model, .env mein key chahiye
uv run pytest projects\p01_typed_tool_agent
```

## 2. Data (fake, hard-coded, `p01_tools.py` mein)

```python
ORDERS = {
    "A100": {"status": "shipped", "delivered_days_ago": None, "eta": "Friday"},
    "B200": {"status": "delivered", "delivered_days_ago": 10, "eta": None},
    "C300": {"status": "delivered", "delivered_days_ago": 45, "eta": None},
}
```
Teen orders teen alag situations cover karte hain: raaste mein, refund-eligible, refund-expired.

## 3. Tools: exact spec

### `lookup_order(order_id: str) -> str`
- Input ko `strip().upper()` karo (`" b200 "` bhi chalna chahiye).
- Mila toh yeh **exact format**: `status=delivered; delivered_days_ago=10; eta=None`
- Nahi mila toh **exception nahi**, yeh string: `NOT_FOUND: no order with id zzz` (user ka diya hua ID jaise tha waise).
- Docstring mein likho **kab** use karna hai ("jab user kisi order ka status ya delivery poochhe") aur ID ka format (jaise `A100`).

### `refund_policy(days_since_delivery: int) -> str`
- `days <= 30` -> `ELIGIBLE`, warna `NOT_ELIGIBLE`.
- `days_since_delivery` 0 se kam ho toh `INVALID: days must be >= 0`.
- Docstring mein likho ki yeh tabhi chalao jab order **delivered** ho, aur din `lookup_order` ke `delivered_days_ago` se lo.

Check karo ki model ko kya dikhta hai:
```python
print(lookup_order.tool_call_schema.model_json_schema()["properties"])  # sirf "order_id"
```

## 4. Structured answer (`p01_schemas.py`)

```python
class SupportAnswer(BaseModel):
    answer: str  # customer ko dikhane wala jawab, 1-3 line
    order_id: str | None = None  # jis order ki baat hui, nahi hui toh None
    needs_human: bool = False  # sach: order NOT_FOUND ho, ya policy se bahar ka sawaal ho
```
Field descriptions (`Field(description=...)`) likho. Structured output mein model yahi descriptions padhta hai.

## 5. Agent (`p01_agent.py`)

```python
def build_agent(model):
    # create_agent(model, tools=[...], system_prompt=SYSTEM_PROMPT,
    #              response_format=ToolStrategy(SupportAnswer),
    #              checkpointer=InMemorySaver(...))   # section 8 dekho (serde warning)
```

`SYSTEM_PROMPT` mein yeh 4 rules **zaroor** ho:
1. Tum order-support agent ho.
2. Order ka status ya refund eligibility **guess mat karo**, sirf tools se lo.
3. Order mila nahi (`NOT_FOUND`) toh `needs_human=True`.
4. Jawab chhota aur customer ki bhasha mein.

## 6. Scenarios (inhi ko demo aur test dono mein use karo)

| # | Thread | User message | Expected tools (order mein) | Expected `SupportAnswer` |
|---|---|---|---|---|
| S1 | t1 | "B200 kahan hai?" | `lookup_order("B200")` | `order_id="B200"`, `needs_human=False`, answer mein "delivered" |
| S2 | t1 (follow-up) | "isme refund mil sakta hai?" | `refund_policy(10)` (order ID dobara nahi diya!) | `order_id="B200"`, answer mein "eligible" |
| S3 | t2 | "C300 ka refund chahiye" | `lookup_order("C300")`, `refund_policy(45)` | `order_id="C300"`, answer mein "not eligible" |
| S4 | t3 | "zzz999 kahan hai?" | `lookup_order("zzz999")` | `order_id=None`, `needs_human=True` |

S2 hi asli test hai ki memory kaam kar rahi hai: model ko B200 pichle turn se yaad hona chahiye.

## 7. Offline mode: scripted model (pehle yahi banao)

Asli model ke bina agent ko chalane ke liye `ex12` ka pattern lo:

```python
class Scripted(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self  # asli model yahan schema attach karta hai; fake ko zaroorat nahi
```
Script ek iterator hai: har model call ek AIMessage deta hai. `ToolStrategy` ke saath **structured answer ek tool call hota hai jiska naam schema ka naam hai** (`"SupportAnswer"`).

S1 + S2 ka script (4 model calls):
```
call 1: tool_call lookup_order(order_id="B200")
call 2: tool_call SupportAnswer(answer="B200 delivered 10 din pehle.", order_id="B200", needs_human=False)
call 3: tool_call refund_policy(days_since_delivery=10)
call 4: tool_call SupportAnswer(answer="Refund eligible hai.", order_id="B200", needs_human=False)
```
Ek chhota helper `call(name, id, **args)` banao jo `AIMessage("", tool_calls=[...])` deta hai.

**Yaad rakho:** scripted model ki akal test nahi ho rahi. Test yeh check karta hai ki **tumhara wiring** sahi hai: tools chalte hain, state banti hai, memory judti hai, structured output nikalta hai.

## 8. Do cheezein jo pehle se bata deta hoon (verified)

**(a) Message count.** `ToolStrategy` ke saath har turn ke messages mein structured answer ka tool call aur uska `"Returning structured response: ..."` wala ToolMessage bhi aata hai. S1 ke baad `len(messages) == 5`:
```
human, ai(lookup_order call), tool(result), ai(SupportAnswer call), tool("Returning structured response...")
```
S2 ke baad same thread par `len(messages) == 10`. Naye thread par fresh 5.

**(b) Serde warning.** Checkpointer state mein tumhara `SupportAnswer` object save karta hai. Isliye chalane par yeh warning aati hai:
`Deserializing unregistered type ... SupportAnswer from checkpoint. This will be blocked in a future version.`
Abhi yeh sirf warning hai, par aage ke version mein block hoga. Fix (is project mein hi karo, 3 line):
```python
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

saver = InMemorySaver(
    serde=JsonPlusSerializer(allowed_msgpack_modules=[("p01_schemas", "SupportAnswer")])
)
```
Module ka naam wahi hona chahiye jahan class likhi hai (isiliye `p01_schemas.py` alag file hai). Fix ke baad warning nahi aani chahiye, yeh test mein check karo (`warnings` / `capfd`).

## 9. Live mode (`--live`)

- `load_dotenv()`, phir `init_chat_model(os.getenv("MODEL", "anthropic:claude-sonnet-4-6"), temperature=0, max_retries=3, timeout=60)`. Model name apne provider ki current list se lo.
- Wahi S1, S2, S4 scenarios chalao, **S2 ke liye same `thread_id`**.
- Har run ke end mein token usage print karo (`get_usage_metadata_callback`).
- Live output ko `README.md` mein paste karo (answer text alag ho sakta hai, uski chinta nahi, tools aur fields dekho).

## 10. Tests (`test_p01_agent.py`): kam se kam 7

| Test | Kya assert hota hai |
|---|---|
| `test_lookup_found` | `lookup_order.invoke({"order_id": " b200 "})` == `"status=delivered; delivered_days_ago=10; eta=None"` |
| `test_lookup_not_found` | `startswith("NOT_FOUND")`, koi exception nahi |
| `test_refund_boundaries` | 30 -> `ELIGIBLE`, 31 -> `NOT_ELIGIBLE`, -1 -> `INVALID...` |
| `test_s1_structured` | S1 ke baad `structured_response.order_id == "B200"` aur `isinstance(..., SupportAnswer)` |
| `test_s2_memory` | same thread par dusra turn: `structured_response.order_id == "B200"`, aur `refund_policy` tool ke ToolMessage ka content `"ELIGIBLE"` |
| `test_new_thread_forgets` | naya `thread_id`: messages ka count 5 (10 nahi) |
| `test_not_found_needs_human` | S4 ka script: `needs_human is True`, `order_id is None` |

Bonus test: `test_no_serde_warning` (section 8b).

## 11. Milestones (is order mein)

1. `p01_tools.py` + tool tests. `uv run pytest` green. (10 min)
2. `p01_schemas.py`, `p01_agent.py` with scripted S1. Message trail print karke dekho aur section 8(a) se milao. (15 min)
3. S2 (memory), S3, S4 scripts, baaki tests. (10 min)
4. Serde warning fix. (5 min)
5. `run_p01.py` offline demo, phir `--live`. (10 min)
6. `README.md` aur commit. (5 min)

## 12. Done checklist
- [ ] 2 tools, type hints aur docstring ke saath; NOT_FOUND exception nahi uthata.
- [ ] S1-S4 sab scripted tests pass (bina key ke).
- [ ] S2 mein order ID dobara diye bina `order_id="B200"` aata hai.
- [ ] `structured_response` ek `SupportAnswer` instance hai.
- [ ] Serde warning nahi aata.
- [ ] `--live` chalta hai, aur output README mein hai.
- [ ] `uv run ruff check . && uv run ruff format .` clean, pre-commit pass.
- [ ] `README.md`: kya karta hai, kaise chalaye (offline aur live), message trail ka ek chhota example, 3 design decisions, ek "kya galat gaya" line.

## 13. Break it (zaroor karo, har ek ka result README mein 1 line)

1. **Tool crash:** `lookup_order` mein `raise RuntimeError("db down")` daalo (scripted S1). Run crash hota hai? (Hint: `ex12` section 2.) Phir `@wrap_tool_call` se error ko ToolMessage mein badlo, aur agent ko `needs_human=True` bolte dekho.
2. **Naya thread, follow-up:** S2 ko `t2` par chalao (S1 ke bina). `order_id` kya aata hai aur model kya karta hai? Memory kis cheez se judi hai?
3. **Docstring hatao:** `refund_policy` ka docstring khaali karo. `create_agent` / tool banane par kya error aata hai?
4. **Galat type:** scripted model se `refund_policy(days_since_delivery="das")` bulwao. Agent crash karta hai ya tool-error message wapas jaata hai? (`ex12` ka ToolNode part.)
5. **Prompt se rule hatao:** "guess mat karo" wali line hatao, live model par S4 chalao. Kya model order status invent karta hai?

## 14. Stretch
- `ToolStrategy(SupportAnswer)` vs `ProviderStrategy(SupportAnswer)`: message count aur behavior mein farak dekho (live, jahan provider support kare).
- `tool` ko `ToolRuntime` se `thread_id` ya `user_id` (context) padhwao: `context_schema` mein `customer_id`, aur `lookup_order` sirf **us customer ke** orders dikhaye. (Yeh aage security ka pehla step hai.)
- Streaming: `agent.stream(..., stream_mode="updates")` se har step print karo aur `model` / `tools` node names pehchano.

## Atko toh
Pehle `ex12` ka matching section dekho, phir doc ka `langchain/agents.md` aur `langchain/structured-output.md`. Phir bhi atko toh woh code ka chhota hissa paste karke poochho.
