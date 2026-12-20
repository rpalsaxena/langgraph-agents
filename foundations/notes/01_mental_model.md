# 01 - Mental Model: kaunsa tool kab?

## Bada Picture
LangChain ki duniya mein teen layers hain: runtime, framework aur harness. Yeh farak clear ho gaya, toh har project ke shuru mein "kya use karun" ka jawab 30 second mein mil jayega.

## Story: teeno alag kyun hain?
Prototype agent banana aasaan hai. Mushkil hai use production mein reliable rakhna. Server beech mein crash ho gaya toh? Insaan ka approval do din baad aaya toh? In problems ka jawab **LangGraph** hai. Lekin har baar itna low-level kaam kaun kare? Isliye upar **LangChain** hai, jo ready-made agent loop deta hai. Aur lambe, khule kaam ke liye **Deep Agents** hai, jisme planning, files aur subagents pehle se lage hain.

## Dhaba analogy (poore course mein yahi chalegi)
- **LangGraph = kitchen ka system.** Order slip, kaunsa cook kab kaam karega, bijli gayi toh kahan se shuru karna hai.
- **LangChain = trained cook.** Saamaan (tools) do, dish ban jayegi.
- **Deep Agents = poori catering team.** "Shaadi ka khana sambhalo" bolo, woh khud plan karegi aur kaam baantegi.

| | Runtime | Framework | Harness |
|---|---|---|---|
| Is stack mein | LangGraph | LangChain 1.x | Deep Agents |
| Kya deta hai | Durable execution, streaming, human-in-the-loop, persistence | Model, tool, agent loop, middleware | Planning, virtual filesystem, subagents |
| Kab | Flow par poora control chahiye | Jaldi ek standard agent chahiye | Lamba, multi-step, unpredictable kaam |
| Aise aur | Temporal, Inngest | CrewAI, OpenAI Agents SDK, LlamaIndex | Claude Agent SDK, Manus |

LangChain aur Deep Agents dono LangGraph ke upar bane hain. LangGraph akela bhi chalta hai; use LangChain ki zaroorat nahi.

> Quick recap: LangGraph control deta hai, LangChain speed deta hai, Deep Agents autonomy deta hai.

## Formula: Agent = Model + Harness
Model dimaag hai. Harness uske aas-paas ki har cheez hai: prompt, tools aur middleware. Harness ka kaam hai sahi context sahi time par model tak pahunchana. `create_agent` khud ek chhota, configurable harness hai.

## Example: kaunsa chunoge?
1. **"Order status batane wala bot."** Ek model, do tools. `create_agent` kaafi hai.
2. **"Refund 5000 se upar ho toh manager approve kare, fail ho toh retry."** Routing, pause aur retry chahiye. LangGraph Graph API.
3. **"Purana Python script hai, bas crash ke baad resume chahiye."** Functional API: `@entrypoint` aur `@task`.
4. **"Competitor research karke 20-page report banao."** Deep Agents.

Simple se shuru karo. Control kam pade tabhi ek layer neeche jao.

## Purana code kaise pehchano (v1 migration)
Internet par bahut saare tutorials v1 se pehle ke hain. Yeh table red-flag list hai.

| Purana dikhe | Naya likho |
|---|---|
| `from langgraph.prebuilt import create_react_agent` | `from langchain.agents import create_agent` |
| `prompt=` | `system_prompt=` |
| `pre_model_hook`, `post_model_hook` | Middleware: `before_model`, `after_model` |
| Agent ka Pydantic state | Sirf `TypedDict`, `langchain.agents.AgentState` se |
| `model.bind_tools(...)` karke agent ko dena | Model aur tools alag-alag do |
| Streaming mein node ka naam `"agent"` | `"model"` |
| Static data `config["configurable"]` mein | `context=` argument |
| `LLMChain`, `langchain.retrievers`, `langchain.hub` | `langchain-classic` package |
| `MessageGraph`, `ValidationNode` | `StateGraph` with `messages`; validation `create_agent` khud karta hai |
| `create_supervisor` | Subagents pattern (Category 4) |

Achhi khabar: `StateGraph`, `Command`, `Send`, `interrupt()` aur checkpointers v1 mein waise hi chalte hain. LangChain 1.5+ ko Python 3.11+ chahiye.

## Production mein code badalna
Restaurant ne menu badla, par ek order abhi adhoora hai. LangGraph purane order par bhi **naya** code chalata hai. Isliye:
- Jis node par koi thread ruka hua hai, uska naam mat badlo aur use mat hatao. Resume fail hoga.
- Naya state field `NotRequired` rakho, kyunki purane checkpoints mein woh hoga hi nahi.
- Rename do step mein karo: pehle naya add karo, baad mein purana hatao.
- Edges badalna safe hai, kyunki edges checkpoint mein save nahi hote.

## Providers aur models
Har provider ka apna package hai, jaise `langchain-anthropic`, par interface same hai. Isliye model badalna ek string ka kaam hai. Model ka naam seedha provider ko jaata hai, isliye naye model ke liye aam taur par LangChain update nahi chahiye. OpenRouter ya LiteLLM jaise **routers** ek hi jagah se kai providers dete hain.

## MAF se connection
Yeh table meri general knowledge se hai, in docs se nahi. MAF ko yahan Microsoft Agent Framework maana hai. M1.5 mein MAF docs se verify karke apna version banao.

| MAF | LangGraph / LangChain |
|---|---|
| Agent | `create_agent` |
| Workflow, `WorkflowBuilder` | `StateGraph` |
| Executor | Node |
| Executors ke beech typed messages | Shared state + reducers |
| Checkpoint storage | Checkpointer |
| Human ke liye request/response | `interrupt()` + `Command(resume=...)` |

Sabse bada mindset shift: MAF workflow mein data zyada tar **message** bankar edge par chalta hai. LangGraph mein sab ek **shared slip** (state) padhte-likhte hain.

## Remember Karo
- Pehle `create_agent` socho; control chahiye toh LangGraph.
- Deep Agents harness hai, LangGraph runtime hai.
- `create_react_agent` dikhe toh tutorial purana hai.
- Ruke hue thread ka node rename mat karo.

## Khud ko test karo
1. Approval wala refund flow kis layer mein, aur kyun?
2. Durable execution kaunsi layer deti hai?
3. Tutorial mein `prompt=` aur `"agent"` node dikha. Kya samjhe?

<details><summary>Answers</summary>

1. LangGraph, kyunki routing, pause aur retry par explicit control chahiye.
2. Runtime, yaani LangGraph.
3. v1 se pehle ka code hai. `system_prompt=` aur `"model"` use karo.
</details>
