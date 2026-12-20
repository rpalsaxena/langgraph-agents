"""Generate 00_START_HERE.md and tracker.html from tasks.json.

Usage (from this folder):  python build_foundation.py
Fails if any in-scope docs page is not assigned to a task (so nothing is skipped).
"""

import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
DOCS = HERE.parent / ".reference" / "docs" / "oss" / "python"
data = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
mods = data["modules"]

TYPE_NAME = {"R": "Read", "B": "Build", "X": "Break it", "V": "Verify / write-up"}

# Every page that belongs to Categories 1-2 of docs/roadmap.md must be assigned.
SCOPE = [
    "concepts/products.md",
    "concepts/providers-and-models.md",
    "migrate/langgraph-v1.md",
    "migrate/langchain-v1.md",
    *[
        f"langchain/{n}.md"
        for n in (
            "overview",
            "philosophy",
            "install",
            "component-architecture",
            "quickstart",
            "models",
            "messages",
            "tools",
            "structured-output",
            "agents",
            "runtime",
        )
    ],
    *[
        f"langgraph/{n}.md"
        for n in (
            "overview",
            "quickstart",
            "thinking-in-graph-api",
            "graph-api",
            "graph-api-state",
            "graph-api-nodes",
            "graph-api-control-flow",
            "graph-api-send-command",
            "graph-api-visualize",
            "use-graph-api",
            "functional-api",
            "pregel",
            "use-subgraphs",
            "workflows-agents",
            "backward-compatibility",
            "fault-tolerance",
        )
    ],
]

assigned = defaultdict(list)
for m in mods:
    for t in m["tasks"]:
        for d in t["docs"]:
            assigned[d].append(t["id"])

missing = [p for p in SCOPE if p not in assigned]
nonexistent = [p for p in assigned if not (DOCS / p).exists()]
if missing or nonexistent:
    raise SystemExit(f"UNASSIGNED docs: {missing}\nMISSING files: {nonexistent}")

total = sum(t["min"] for m in mods for t in m["tasks"])
by_type = defaultdict(int)
for m in mods:
    for t in m["tasks"]:
        by_type[t["type"]] += t["min"]


def hrs(mins: int) -> str:
    return f"{mins / 60:.1f} h"


L = []
a = L.append
a("# LangGraph Foundations - Yahan se shuru karo\n")
a(
    "Yeh [docs/roadmap.md](../docs/roadmap.md) ki **Category 1 (Foundations)** aur **Category 2 (Graph runtime)** ka study material hai. "
    "Notes Hinglish mein hain, aur ek dhaba kitchen ki kahani poore course mein chalti hai.\n"
)
a(
    "Sab kuch **langgraph 1.3.5, langchain 1.7.0, langchain-core 1.9.5** par bana hai ([pyproject.toml](../pyproject.toml), [uv.lock](../uv.lock)). "
    "11 offline exercises aur notes ke saare `python` examples chala kar check kiye gaye. `ex10` ko live API key chahiye; uska abhi sirf `--dry` check hua hai.\n"
)
a(f"## Kitna time: lagbhag {hrs(total)}\n")
a("| Type | Matlab | Time |\n|---|---|---|")
for k in "RBXV":
    a(f"| **{k}** | {TYPE_NAME[k]} | {hrs(by_type[k])} ({by_type[k] * 100 / total:.0f}%) |")
a(
    f"\n10 ghante/hafta par lagbhag {total / 600:.1f} hafte, 15 par {total / 900:.1f} hafte. Yeh estimates hain; pehle do modules ke baad apni speed se adjust karo.\n"
)
a("## Pehle 10 minute\n")
a("PowerShell mein, repo root (`LangGraph`) se:\n")
a("```powershell\nuv run python foundations\\exercises\\ex01_hello_graph.py\n```\n")
a(
    "Phir [note 01](notes/01_mental_model.md) padho aur [tracker.html](tracker.html) browser mein kholo.\n"
)
a("## Har module kaise karein\n")
a(
    "1. **Note padho.** Pehle kahani samjho, phir docs.\n"
    "2. **Docs padho.** Jo pages module mein likhe hain, bas wahi.\n"
    "3. **Predict karo, phir exercise chalao.** Output pehle kaagaz par likho.\n"
    "4. **Todo.** Break-it task mein jaan-boojh kar error lao.\n"
    "5. **Note band karke 5 lines likho.** Phir 'Khud ko test karo' ke sawaal.\n"
    "\nExercise ke `TASK` ke jawab [09_task_solutions.md](notes/09_task_solutions.md) mein hain. Pehle khud try karo.\n"
)
a("## Modules ek nazar mein\n")
a("| Module | Topic | Time | Note | Kab samjhein ki ho gaya |\n|---|---|---|---|---|")
for m in mods:
    mt = sum(t["min"] for t in m["tasks"])
    note = f"[{m['notes']}](notes/{m['notes']})" if m["notes"] else "-"
    a(f"| **{m['id']}** | {m['title']} | {hrs(mt)} | {note} | {m['done_when']} |")
a("")
a("## Task board\n")
for m in mods:
    mt = sum(t["min"] for t in m["tasks"])
    a(f"### {m['id']} - {m['title']}  ({hrs(mt)})\n")
    a(f"**Goal:** {m['goal']}  \n**Ho gaya jab:** {m['done_when']}\n")
    a(
        "| # | Type | Min | Task | Docs (under `.reference/docs/oss/python/`) | Exercise |\n|---|---|---|---|---|---|"
    )
    for t in m["tasks"]:
        docs = "<br>".join(f"`{d}`" for d in t["docs"]) or "-"
        ex = ", ".join(t["ex"]) or "-"
        a(f"| {t['id']} | {t['type']} | {t['min']} | {t['title']} | {docs} | {ex} |")
    a("")
a("## Is phase ke 6 projects (50 mein se)\n")
a("| ID | Project | Task | Pehle kya chahiye |\n|---|---|---|---|")
proj = [(t["project"], t["title"], t["id"]) for m in mods for t in m["tasks"] if "project" in t]
builds = {
    "P01": "-",
    "P02": "M3, M4",
    "P03": "P02",
    "P04": "M3, M6",
    "P05": "M4, M7",
    "P06": "Upar ka sab",
}
for pid, title, tid in proj:
    a(f"| {pid} | {title.split(': ', 1)[-1]} | {tid} | {builds.get(pid, '-')} |")
a(
    "\nP02, P03 aur P06 ek hi email agent ko bada karte hain. Yahi **spine project** hai, jo saari 11 categories mein badhta rahega.\n"
)
a("## Coverage map: kaunsa docs page kis task mein\n")
a("| Docs page | Task |\n|---|---|")
for p in SCOPE:
    a(f"| `{p}` | {', '.join(assigned[p])} |")
a("\nYeh list script se check hoti hai: koi page chhoota toh build fail ho jaata hai.\n")
a("## Notes mein kya nahi hai\n")
a(
    "- Har page ka saar hai, har option nahi. Multimodal, prompt caching, dynamic tools, headless tools aur server-side tools ke liye docs page kholo.\n"
    "- Persistence, interrupts, streaming aur middleware yahan sirf zaroorat bhar hain. Unki gehrai agli categories mein hai.\n"
    "- Docs ke kuch model names tumhare account par na chalein toh provider ki current list dekho.\n"
)
(HERE / "00_START_HERE.md").write_text("\n".join(L), encoding="utf-8")

# ------------------------------- tracker.html ---------------------------------
payload = json.dumps(mods)
html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LangGraph Foundations - Tracker</title>
<style>
:root{--bg:#fafaf8;--card:#fff;--ink:#1d1d1f;--mut:#6b6b70;--line:#e4e4e0;--acc:#2f5fd0;--ok:#1f8a4c}
@media(prefers-color-scheme:dark){:root{--bg:#141416;--card:#1c1c1f;--ink:#ececee;--mut:#9a9aa2;--line:#2c2c31;--acc:#7da2ff;--ok:#4cc582}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,Segoe UI,sans-serif}
main{max-width:920px;margin:0 auto;padding:24px 16px 80px}h1{font-size:22px;margin:0 0 4px}
.sub{color:var(--mut);margin:0 0 18px}.bar{height:10px;background:var(--line);border-radius:6px;overflow:hidden}
.bar>i{display:block;height:100%;background:var(--ok);width:0;transition:width .25s}
.stats{display:flex;gap:18px;flex-wrap:wrap;margin:10px 0 18px;color:var(--mut);font-size:13px}.stats b{color:var(--ink)}
.filters{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:16px}
.filters button{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:5px 11px;border-radius:999px;cursor:pointer;font-size:13px}
.filters button.on{background:var(--acc);border-color:var(--acc);color:#fff}
details{background:var(--card);border:1px solid var(--line);border-radius:10px;margin-bottom:12px}
summary{cursor:pointer;padding:12px 14px;display:flex;gap:10px;align-items:center;list-style:none}
summary::-webkit-details-marker{display:none}.mid{font-weight:700;color:var(--acc);min-width:30px}
.mt{flex:1;font-weight:600}.mm{color:var(--mut);font-size:13px;white-space:nowrap}
.mod-bar{height:4px;background:var(--line)}.mod-bar>i{display:block;height:100%;background:var(--ok);width:0}
.goal{padding:10px 14px;color:var(--mut);font-size:13px;border-top:1px solid var(--line)}
.task{display:grid;grid-template-columns:22px 34px 44px 1fr;gap:8px;padding:9px 14px;border-top:1px solid var(--line);align-items:start}
.task.done .tt{color:var(--mut);text-decoration:line-through}.badge{font-size:11px;font-weight:700;border-radius:4px;padding:1px 6px;text-align:center;color:#fff}
.R{background:#2f5fd0}.B{background:#1f8a4c}.X{background:#c0392b}.V{background:#8e44ad}
.tid{color:var(--mut);font-size:13px}.meta{display:block;color:var(--mut);font-size:12px;margin-top:2px}
.meta code{background:var(--bg);padding:0 4px;border-radius:3px}.proj{color:var(--acc);font-weight:600}
input[type=checkbox]{width:17px;height:17px;margin-top:3px;accent-color:var(--ok)}
button.reset{margin-top:24px;border:1px solid var(--line);background:none;color:var(--mut);padding:6px 12px;border-radius:6px;cursor:pointer}
</style></head><body><main>
<h1>LangGraph Foundations - Tracker</h1>
<p class="sub">Padho, banao, todo, phir bina dekhe yaad karo. Progress isi browser mein save hoti hai.</p>
<div class="bar"><i id="pbar"></i></div>
<div class="stats" id="stats"></div>
<div class="filters" id="filters"></div>
<div id="mods"></div>
<button class="reset" id="reset">Reset progress</button>
</main>
<script>
const MODS = __PAYLOAD__;
const KEY = "langgraph-foundation-v1";
const NAMES = {R:"Read",B:"Build",X:"Break it",V:"Verify"};
let done = JSON.parse(localStorage.getItem(KEY) || "{}"), filter = "ALL";
const hrs = m => (m/60).toFixed(1)+" h";
const all = MODS.flatMap(m => m.tasks);
const total = all.reduce((s,t)=>s+t.min,0);
function save(){localStorage.setItem(KEY, JSON.stringify(done));}
function render(){
  const doneMin = all.filter(t=>done[t.id]).reduce((s,t)=>s+t.min,0);
  document.getElementById("pbar").style.width = (100*doneMin/total)+"%";
  const cnt = all.filter(t=>done[t.id]).length;
  document.getElementById("stats").innerHTML =
    `<span><b>${cnt}</b> / ${all.length} tasks</span><span><b>${hrs(doneMin)}</b> of ${hrs(total)} done</span><span><b>${hrs(total-doneMin)}</b> remaining</span><span><b>${Math.round(100*doneMin/total)}%</b></span>`;
  const f = document.getElementById("filters"); f.innerHTML = "";
  ["ALL","R","B","X","V"].forEach(k=>{const b=document.createElement("button");b.textContent=k==="ALL"?"All":NAMES[k];if(filter===k)b.className="on";b.onclick=()=>{filter=k;render()};f.appendChild(b)});
  const root = document.getElementById("mods"); const open = new Set([...root.querySelectorAll("details[open]")].map(d=>d.dataset.id));
  root.innerHTML = MODS.map(m=>{
    const ts = m.tasks.filter(t=>filter==="ALL"||t.type===filter);
    const mt = m.tasks.reduce((s,t)=>s+t.min,0), md = m.tasks.filter(t=>done[t.id]).reduce((s,t)=>s+t.min,0);
    if(!ts.length) return "";
    return `<details data-id="${m.id}" ${open.has(m.id)||(open.size===0&&m.id==="M0")?"open":""}>
      <summary><span class="mid">${m.id}</span><span class="mt">${m.title}</span><span class="mm">${hrs(md)} / ${hrs(mt)}</span></summary>
      <div class="mod-bar"><i style="width:${100*md/mt}%"></i></div>
      <div class="goal"><b>Goal:</b> ${m.goal}<br><b>Ho gaya jab:</b> ${m.done_when}${m.notes?`<br><b>Note:</b> notes/${m.notes}`:""}</div>
      ${ts.map(t=>`<label class="task ${done[t.id]?"done":""}"><input type="checkbox" data-id="${t.id}" ${done[t.id]?"checked":""}>
        <span class="tid">${t.id}</span><span class="badge ${t.type}">${t.type}</span>
        <span><span class="tt">${t.project?`<span class="proj">${t.project}</span> `:""}${t.title}</span> <span class="mm">${t.min} min</span>
        ${(t.docs.length||t.ex.length)?`<span class="meta">${t.docs.map(d=>`<code>${d}</code>`).join(" ")} ${t.ex.map(e=>`<code>${e}</code>`).join(" ")}</span>`:""}</span></label>`).join("")}
    </details>`}).join("");
  root.querySelectorAll("input[type=checkbox]").forEach(c=>c.onchange=()=>{done[c.dataset.id]=c.checked;if(!c.checked)delete done[c.dataset.id];save();render()});
}
document.getElementById("reset").onclick=()=>{if(confirm("Reset all progress?")){done={};save();render()}};
render();
</script></body></html>
""".replace("__PAYLOAD__", payload)
(HERE / "tracker.html").write_text(html, encoding="utf-8")
print(
    f"OK: {total} min ({hrs(total)}), {sum(len(m['tasks']) for m in mods)} tasks, {len(SCOPE)} docs pages all assigned"
)
