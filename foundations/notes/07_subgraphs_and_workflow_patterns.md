# 07 - Subgraphs aur 5 Workflow Patterns

## Bada Picture
Subgraph matlab graph ke andar graph. Patterns matlab woh paanch shapes jo AI workflows mein baar-baar milti hain. Yeh pehchaan aa gayi toh design bahut tez ho jaata hai.

# Part A: Subgraphs

## Analogy: tandoor section
Badi kitchen mein tandoor ka apna section hai, apne cooks, apna process. Main kitchen ko bas itna pata hai: aata do, naan lo.

## Do tareeke

| | Seedha node banao | Wrapper function |
|---|---|---|
| Kab | State keys same hain | State alag hai |
| Kaise | `add_node("sub", compiled_sub)` | Andar `sub.invoke(...)`, phir result map karo |

```python
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START


class Tandoor(TypedDict, total=False):
    atta: str
    naan: str


tandoor = (
    StateGraph(Tandoor)
    .add_node("bake", lambda s: {"naan": s["atta"] + " naan"})
    .add_edge(START, "bake")
    .compile()
)


class Kitchen(TypedDict, total=False):
    order: str
    plate: str


def call_tandoor(s: Kitchen):
    result = tandoor.invoke({"atta": s["order"]})  # parent -> sub
    return {"plate": result["naan"]}  # sub -> parent


kitchen = StateGraph(Kitchen).add_node("t", call_tandoor).add_edge(START, "t").compile()
assert kitchen.invoke({"order": "garlic"})["plate"] == "garlic naan"
```

Confusion ho toh wrapper lo. Boundary saaf rehti hai.

### Trap: photocopy wala bug
Shared key par `operator.add` ho toh result `['pre', 'pre', 'sub', 'post']` aata hai (`ex08`). Subgraph ko poori list mili, usne poori list wapas di, aur parent ne use phir se jod diya. Ilaaj: wrapper se sirf naya hissa lautao. Chat messages mein `add_messages` use karo; woh id se pehchanta hai, aur hamare test mein duplicate nahi aaya.

### Subgraph se parent ke node par jaana
`Command(update=..., goto="manager", graph=Command.PARENT)`.
- Return type sirf `-> Command` likho. `Command[Literal["manager"]]` likha toh subgraph compile nahi hoga, kyunki `manager` uske andar hai hi nahi.
- Docs shared key par parent mein reducer rakhne ko kehte hain. Hamare chhote test mein bina reducer error nahi aaya, value bas overwrite hui.

### Subgraph ki yaaddasht

| `compile(checkpointer=...)` | Behaviour | Example |
|---|---|---|
| `None`, default | Har call fresh, par interrupt chalega | Zyada tar subagents |
| `True` | Same thread par pichli calls yaad | Research assistant jise follow-up milte hain |
| `False` | Kuch save nahi, interrupt bhi nahi | Simple calculation |

Pehle do ke liye parent mein checkpointer hona chahiye. Andar ke steps dekhne ke liye `stream(..., subgraphs=True)`, aur ruke hue subgraph ki state ke liye `graph.get_state(cfg, subgraphs=True)`.

# Part B: 5 Patterns
**Workflow** mein raasta tum tay karte ho. **Agent** mein model tay karta hai. Pehle workflow try karo, woh zyada predictable hai. Paanchon ka chalne wala code `ex11` mein hai.

### 1. Prompt chaining: assembly line
Draft likho, check karo, polish karo. Har step pichle ka output leta hai.
**Example:** blog outline, phir draft, phir Hinglish translation. Beech mein saste code-check (gate) lagao.
**Khatra:** pehle step ki galti aage tak jaati hai.

### 2. Parallelization: ek saath kaam
**Example:** ek resume par grammar check, skills match aur PII check saath mein. Ya same sawaal teen baar poocho aur majority lo.
**Khatra:** reducer bhool jaana.

### 3. Routing: hospital ka reception
**Example:** support ticket. Billing ko alag prompt, technical ko alag, aasaan sawaal saste model ko.
**Khatra:** galat classification matlab poora galat raasta. "Pata nahi" wala route bhi rakho.

### 4. Orchestrator-worker: project manager
Pehle plan banta hai, phir har hisse ke liye worker, phir sab jodo. Parallelization se farak: yahan worker kitne honge, yeh **runtime** par pata chalta hai. Isliye `Send`.
**Example:** "AI in healthcare" report. Planner ne 5 sections nikale, 5 writers chale.
**Khatra:** planner ne 50 sections bana diye. Cap lagao.

### 5. Evaluator-optimizer: teacher aur student
Ek likhta hai, doosra check karke feedback deta hai, phir se likho.
**Example:** translation, ya SQL likho, chalao, error aaye toh theek karo.
**Khatra:** teacher kabhi khush nahi hota. Attempt cap **zaroori** hai.

## Kaunsa kab? Yeh sawaal poocho
1. Steps fixed hain, ek ke baad ek? **Chaining.**
2. Steps fixed aur independent? **Parallelization.**
3. Input ke types alag hain? **Routing.**
4. Kitne subtasks, pehle pata nahi? **Orchestrator-worker.**
5. "Achha" ka criteria clear hai aur sudhaar se fayda hota hai? **Evaluator-optimizer.**
6. Steps hi pehle se nahi pata? **Agent.**

Yaad rakhne ki trick, C-P-R-O-E: "**C**hai **P**eeke **R**oz **O**rder **E**xecute karo".

Asli systems inhe milate hain. P06 email agent mein routing hai, andar agent hai, aur reply par evaluator lag sakta hai.

## Remember Karo
- State alag ho toh wrapper subgraph.
- `operator.add` shared key par duplicate karta hai.
- Workflow pehle, agent baad mein.
- Evaluator loop mein cap.

## Khud ko test karo
1. 10 fixed checks chalane hain. `Send` chahiye?
2. SQL agent apni galat query sudharta hai. Kaunsa pattern?

<details><summary>Answers</summary>

1. Nahi, fixed hain, normal parallel edges kaafi hain.
2. Evaluator-optimizer. Yahan database ka error hi evaluator hai.
</details>
