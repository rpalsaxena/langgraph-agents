# 02 - LangChain Foundations: model, message, tool, agent

## Bada Picture
Yeh paanch building blocks hain: model, messages, tools, structured output aur `create_agent`. LangGraph ke nodes ke andar roz yahi use honge.

## Story
Pehle LLM text leta tha aur text deta tha. Phir chat APIs aaye, jisme messages ki list jaati hai. Phir function calling aaya, jisme model bol sakta hai "yeh function in arguments ke saath chalao". Bas, yahin se aaj ke agents bane.

## 1. Model

```py
from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-sonnet-4-6", temperature=0, timeout=30, max_tokens=1000)

model.invoke("Hi").text  # poora jawab ek saath
for chunk in model.stream("Hi"):
    print(chunk.text, end="")  # type hota hua
model.batch(["2+2?", "Capital of France?"])  # kai sawaal ek saath
```

- `invoke` matlab poori thali ek baar mein. `stream` matlab roti garam-garam aati rahe. `batch` matlab kai tables ka order ek saath.
- `temperature` kam rakho toh output zyada stable hota hai. Classification ke liye 0 achha start hai.
- Network error, 429 aur 5xx par zyada tar models khud retry karte hain. 401 aur 404 par nahi. Default count provider par depend karta hai, isliye important jagah `max_retries` khud set karo.
- **Dhyan do:** model ka retry aur node ka `RetryPolicy` multiply hote hain. 3 model attempts aur 3 node attempts ka matlab 9 calls tak.

> Quick recap: ek string badlo, provider badal gaya.

## 2. Messages: WhatsApp chat jaisa socho

| Message | Kaun bol raha hai |
|---|---|
| `SystemMessage` | Boss ki instructions |
| `HumanMessage` | User |
| `AIMessage` | Model. Isme `text`, `tool_calls`, `usage_metadata` hote hain |
| `ToolMessage` | Tool ka result. `tool_call_id` zaroori hai |

Chat model ko pichli baat yaad nahi rehti. Har call mein poori chat bhejni padti hai.

`tool_call_id` token number jaisa hai. Counter par do order diye, 41 aur 42. Khana aaya toh token se pata chalta hai kiska hai. Har tool call ko uska `ToolMessage` milna hi chahiye.

```python
from langchain.messages import AIMessage, HumanMessage, ToolMessage

chat = [
    HumanMessage("Delhi ka temperature?"),
    AIMessage("", tool_calls=[{"name": "get_temp", "args": {"city": "Delhi"}, "id": "token_41"}]),
    ToolMessage("41 C", tool_call_id="token_41"),  # same token
    AIMessage("Delhi mein 41 degree hai."),
]
assert chat[1].tool_calls[0]["id"] == chat[2].tool_call_id
```

> Quick recap: AI maangta hai, tool deta hai, token number dono ko jodta hai.

## 3. Tools

```python
from langchain.tools import tool


@tool
def search_orders(customer: str, limit: int = 5) -> str:
    """Customer ke recent orders dhoondo. Order history ke sawaal par use karo."""
    return f"{customer} ke {limit} orders"


assert search_orders.name == "search_orders"
assert search_orders.args["limit"]["default"] == 5
```

Model tumhara code **nahi** dekhta. Use sirf naam, docstring aur type hints se bana schema dikhta hai. Docstring hi tool ka advertisement hai, isliye usme likho ki tool **kab** use karna hai.

### ToolRuntime: model se chhupi jaankari
`user_id` model se kabhi mat maango. Woh galat bana sakta hai, ya prompt injection se badalwa diya ja sakta hai. Use runtime se lo:

```py
@tool
def my_balance(runtime: ToolRuntime[Ctx]) -> str:
    """Current user ka balance."""
    return lookup(runtime.context.user_id)  # model ko yeh parameter dikhta hi nahi
```

`ex12` mein verify hua: `whoami(greeting, runtime)` ka schema model ko sirf `['greeting']` dikhata hai.

| `runtime` mein | Matlab |
|---|---|
| `.state` | Is conversation ka data, badalta hai |
| `.context` | Is run ki fixed info, jaise user id |
| `.store` | Long-term memory (Category 3) |
| `.tool_call_id` | Token number |

Isliye `runtime` aur `config` reserved names hain. Apne argument ka naam yeh mat rakho.

### Tool kya return kare?
- **String**: simple jawab.
- **Dict**: structured data.
- **`Command`**: state bhi update karni ho. `ToolMessage` saath dena zaroori hai.
- **`@tool(return_direct=True)`**: tool ka output hi final answer hai, model ke paas wapas nahi jaata.

### Tool phat gaya toh? (`ex12` mein chala kar dekha)

| Galti | Kya hota hai |
|---|---|
| Model ne galat tool name diya | `ToolNode` error message deta hai, model sudhar sakta hai |
| Galat type ka argument | Same, error message jaata hai |
| Tool ke **andar** exception | **Poora run crash** |

Teesri line sabse important hai. Ilaaj: `create_agent` mein `@wrap_tool_call` middleware, ya apne graph mein `ToolNode(..., handle_tool_errors=True)`. Middleware ka poora code `ex12` mein hai.

> Quick recap: model ki galti sambhal li jaati hai, tumhare tool ki galti tumhe sambhalni hai.

## 4. Structured output: form bharwana
"Delhi garam hai, shayad 41" ko parse karna sardard hai. Model se form bharwao:

```py
class Weather(BaseModel):
    city: str
    temp_c: int


model.with_structured_output(Weather).invoke("...")  # akela model
agent = create_agent(model, tools, response_format=Weather)  # agent
result["structured_response"]  # Weather(city='Delhi', temp_c=41)
```

- **ProviderStrategy**: provider ki native structured output facility.
- **ToolStrategy**: form ko nakli tool bana kar bharwaya jaata hai. Baaki models ke liye.
- Sirf schema class doge toh LangChain khud chunega. JSON-schema dict ho toh strategy mein wrap karna zaroori hai.
- `ex12` mein model ne pehle `temp_c="garam"` diya. ToolStrategy ne error wapas bheja aur doosri baar `41` aaya.

## 5. create_agent: sab jod do

```py
agent = create_agent(
    "anthropic:claude-sonnet-4-6",
    tools=[search_orders],
    system_prompt="Tum helpful support agent ho.",
    checkpointer=InMemorySaver(),
)
cfg = {"configurable": {"thread_id": "rahul-chat-1"}}
agent.invoke({"messages": [{"role": "user", "content": "Mera naam Rahul hai"}]}, cfg)
agent.invoke({"messages": [{"role": "user", "content": "Mera naam kya hai?"}]}, cfg)  # yaad hai
```

Andar ka loop: `model` node ne socha aur tool maanga, `tools` node chala, phir wapas `model`. Tool call na ho toh khatam.

`thread_id` chat window ka naam hai. Same id, toh purani baat yaad. Nayi id, toh nayi chat. Checkpointer ke bina `thread_id` kuch yaad nahi rakhta. `InMemorySaver` seekhne ke liye hai; program band, memory gayab.

| Cheez | Kahan rakhein |
|---|---|
| Chat history, jo badalta hai | state |
| User id, jo is run mein fixed hai | `context=` |
| Kaunsi conversation | `thread_id` |

## Remember Karo
- Docstring model ke liye hai, sirf insaan ke liye nahi.
- User id context se, model se nahi.
- Tool ka exception default mein run crash karta hai.
- Memory ke liye checkpointer **aur** same `thread_id`, dono chahiye.

## Practice
`ex09` (loop haath se), `ex12` (offline `create_agent`), `ex10` (live, key chahiye).

## Khud ko test karo
1. `ToolMessage` mein galat `tool_call_id` kyun problem hai?
2. `delete_account(user_id)` tool mein kya khatra hai?
3. Agent doosre message mein naam bhool gaya. Do sabse common wajah?

<details><summary>Answers</summary>

1. Pata nahi chalega result kis call ka hai; har call ka matching result chahiye.
2. Model kisi aur ki id de sakta hai. `runtime.context.user_id` use karo, aur approval bhi lagao.
3. Checkpointer nahi diya, ya `thread_id` badal gaya.
</details>
