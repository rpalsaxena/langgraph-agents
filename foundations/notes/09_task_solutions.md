# 09 - Exercises ke TASK ke jawab

Pehle khud predict karo, phir chalao, phir yahan dekho. Jis jagah prediction galat nikli, wahi asli seekh hai.

**ex01 - parallel `node_b` aur `node_c` dono `text` likhein.** `InvalidUpdateError: Can receive only one value per step`. `text` par reducer nahi hai. Alag keys do ya reducer lagao.

**ex02 - do parallel writes bina reducer.** Wahi error. `Annotated[list, operator.add]` se theek.

**ex03 - `stream_mode="updates"`.** Har chunk mein sirf us node ka update aata hai: `node_1` ka `foo`, `node_2` ka `bar`, `node_3` ka `graph_output`. UI ke liye achha, kyunki "abhi kaunsa step hua" seedha dikhta hai. Dhyan do: private `bar` yahan bhi dikhta hai, isliye client ko bhejne se pehle filter karo.

**ex04 - `max_concurrency=1`.** Result same rehta hai, bas nodes ek-ek karke chalte hain. Parallel updates ke order ki guarantee docs phir bhi nahi dete.

**ex05 - `Command` ke saath static edge `node_a -> node_b`.** `goto="node_b"` ho toh sab theek lagta hai. `goto="node_c"` ho toh b aur c dono chalte hain aur `InvalidUpdateError` aata hai. Khatarnaak bug: kuch inputs par chalega, kuch par nahi.

**ex06 - default `RetryPolicy()`.** `ConnectionError` par 3 attempts. `ValueError` par 1. Built-in `TimeoutError` par bhi 1.

**ex07 - side effect ko entrypoint body mein laao.** Count 2 ho jaata hai: ek pehli baar, ek resume par. Asli duniya mein yeh do emails hain.

**ex08 - pattern C se reducer hatao.** Error nahi aata. Value overwrite hoti hai, toh `child` wala update `escalate` ki value se dab jaata hai. A2 ko `add_messages` par le jao toh duplicate nahi aata, kyunki messages ki id hoti hai.

**ex09 - do hisse.** Pehla: `add_messages` same id wale message ko replace karta hai, `operator.add` duplicate jodta. Doosra: unknown tool par hamare haath se likhe `tool_node` mein `KeyError` aata hai aur run crash. Prebuilt `ToolNode` iski jagah message deta hai: `nope is not a valid tool, try one of [...]`.

**ex10 - live, abhi bina key ke test nahi hua.** Ummeed yeh hai: `human`, `ai` (tool call), `tool`, phir `ai`. Structured output ki wajah se ek extra tool message bhi aa sakta hai. Naye `thread_id` par agent ko "that city" ka pata nahi hoga. Provider badalne ke liye `MODEL` aur uski key badlo.

**ex11 - grader kabhi pass na kare.** Loop 5 attempts ke baad rukta hai, cap ki wajah se. Cap hata do toh `GraphRecursionError` tak chalta rahega, default 10,007 rounds. Live LLM ke saath yeh mehenga sabak hai.

**ex12 - doosra `thread_id`.** 8 ki jagah sirf 2 messages: naya sawaal aur naya jawab. Nayi thread, khaali memory.
