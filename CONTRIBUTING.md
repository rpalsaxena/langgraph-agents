# Development Setup: uv, ruff, pytest, pre-commit

Yeh file ek teacher ki tarah likhi gayi hai. Har step ke saath **kyun** bhi hai, taaki sirf copy-paste na ho. Har step ke end mein **Checkpoint** hai: woh check pass ho tabhi agle step par jao.

Sab commands **PowerShell** mein, LangGraph folder (`e:\AgenticProject\LangGraph`) se chalao.

---

## Pehle yeh jaan lo (2 minute)

| Tool | Kaam | Kyun chahiye |
|---|---|---|
| **uv** | Python version, packages, virtual env, sab ek jagah | pip + venv + pyenv ka kaam ek tool mein; fast aur reproducible |
| **ruff** | Linter (galti pakdega) aur formatter (style theek karega) | Ek tool, do kaam, bahut fast |
| **pytest** | Tests chalata hai | Code ke sahi hone ka proof |
| **pre-commit** | `git commit` se pehle hooks chalata hai | Kharab code repo mein jaane se pehle rok deta hai |

**Ek baat yaad rakho:** `git` root `e:\AgenticProject` hai, LangGraph folder nahi. Pre-commit hooks us repo ke saath chalte hain jo sabse nearest `.git` ho. Isliye hooks sirf tabhi LangGraph folder ke commits par chalenge jab tum yahan `git init` karoge (nested repo). Step 1 mein yeh decision hai.

---

## Step 0: Pehle check karo

**Kyun:** Setup shuru karne se pehle pata ho ki tools kaun se hain, taaki baad mein "kaam kyun nahi kar raha" ka jawab mil sake.

```powershell
uv self update
uv --version
python --version
git --version
```

- `uv self update`: uv ko latest version par laata hai. Purane version mein kuch flags nahi hote.
- Agar `uv self update` error de (pip ya winget se install kiya ho), toh `pip install -U uv` ya `winget upgrade astral-sh.uv` use karo.

**Checkpoint:** `uv --version` mein version dikhe (0.8 se upar, aadarsh roop se latest).

---

## Step 1: Project ban jaye

**Kyun:** `uv init` ek `pyproject.toml` banata hai. Yeh project ki **identity card** hai: naam, Python version, dependencies. Baaki sab isi se judta hai.

```powershell
uv init --bare --name langgraph-agents --python 3.12
```

- `--bare`: `main.py` ya `src/` folder nahi banata, kyunki tumhare paas exercises pehle se hain.
- `--python 3.12`: LangGraph ko 3.11+ chahiye. 3.12 stable aur safe hai. Aur `.python-version` file bhi banati hai, jo batati hai ki yeh project kaun sa Python use karega.

**Git decision (zaroori):** Agar LangGraph folder ko alag repo chahiye, toh ab chalao:
```powershell
git init
```
Agar nahi chahiye, skip karo. Tab hooks parent repo mein chalenge.

**Checkpoint:** `pyproject.toml` aur `.python-version` dikhe. `Get-Content pyproject.toml` se `name = "langgraph-agents"` dikhe.

---

## Step 2: Runtime dependencies (LangGraph aur baaki libraries)

**Kyun:** Yeh woh packages hain jo code chalane ke liye chahiye. **Versions pin** karte hain (`==`), taaki 6 mahine baad bhi wahi behaviour mile. LangGraph jaldi badalta hai, isliye yeh zaroori hai.

```powershell
uv add langgraph==1.3.5 langchain==1.7.0 langchain-core==1.9.5 langchain-anthropic langchain-openai python-dotenv
```

- `langchain-anthropic`, `langchain-openai`: model provider. Sirf woh rakho jo use karoge.
- `python-dotenv`: `.env` file se API keys padhta hai, taaki keys code mein na likhni padein.

**Checkpoint:** `pyproject.toml` ke `dependencies` mein 5 packages dikhein. `uv.lock` file bani ho.

---

## Step 3: Dev tools (sirf development ke liye)

**Kyun:** `--dev` ka matlab hai yeh production code ka hissa nahi hain. Tests aur linters sirf tumhare laptop par chahiye. `dependency-groups` mein alag rakhte hain.

```powershell
uv add --dev ruff pytest pre-commit
```

**Checkpoint:** `pyproject.toml` mein `[dependency-groups]` ke andar `dev` list mein `ruff`, `pytest`, `pre-commit` dikhein. Main `dependencies` mein nahi.

---

## Step 4: Ruff aur pytest ki settings

**Kyun:** Default settings sab kuch ya kuch bhi nahi pakadti. Hum rules chunte hain:
- `E` (style errors), `F` (unused imports/variables, jo tumhari common galti hai), `I` (imports ka order), `B` (bugs ke patterns), `UP` (purana Python syntax).
- `line-length = 100`: Hinglish comments aur long prompts ke liye thoda space.
- `ignore = ["E501"]`: line-too-long ka rule band. `ruff format` code ko khud wrap kar deta hai, aur lambi prompt strings/comments par yeh rule bas shor machata hai (humare exercises mein 48 aise errors aaye the).

`pyproject.toml` ke **end mein** yeh add karo:

```toml
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
ignore = ["E501"]

[tool.pytest.ini_options]
testpaths = ["tests"]
```

`testpaths` pytest ko batata hai ki tests kahan dhoondhe, taaki woh `.venv` jaisi folders mein na bhatke.

**Checkpoint:** `uv run ruff --version` version dikhaye.

### Step 4b: Purani files ko ek baar saaf karo

Agar repo mein pehle se code hai, toh pehli baar lint aur format chala do, warna pre-commit pehle hi commit par sab badal dega:

```powershell
uv run ruff check --fix .
uv run ruff format .
uv run ruff check .
```

**Checkpoint:** aakhri command `All checks passed!` bole. `I001` (import order) jaise errors `--fix` khud theek kar deta hai.

---

## Step 5: Pre-commit: commit se pehle guard

**Kyun:** Hooks har commit se pehle chalte hain. Galti commit tak pahunchne se pehle pakdi jaati hai. Yeh sabse bada time-saver hai.

Hooks ka kaam:
- `trailing-whitespace`: line ke end ke extra spaces hatata hai.
- `end-of-file-fixer`: file ke end mein ek newline rakhta hai.
- `check-yaml`, `check-toml`: config files ke syntax ka check.
- `check-added-large-files`: galti se bade data files (jaise model weights) commit hone se rokta hai.
- `ruff-check --fix`: lint errors ko theek karta hai.
- `ruff-format`: code ki style ek jaisi karta hai.

Root par `.pre-commit-config.yaml` naam ki file banao:

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-toml
      - id: check-added-large-files

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.6
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format
```

`rev` purane ho sakte hain. Ek baar yeh chalao:
```powershell
uv run pre-commit autoupdate
```
Yeh har `rev` ko latest stable tag par le jaata hai.

**Checkpoint:** `.pre-commit-config.yaml` file bani ho, aur `autoupdate` error na de.

---

## Step 6: Smoke test: pehla test

**Kyun:** Pytest bina test file ke **exit code 5** deta hai, jo "no tests collected" hai. Ek trivial test se pata chalta hai ki pytest, Python aur folder structure sahi hain. Yeh ek sanity check hai.

```powershell
New-Item -ItemType Directory -Force tests | Out-Null
Set-Content -Path tests\test_smoke.py -Value "def test_smoke():`n    assert 1 + 1 == 2" -Encoding utf8
```

Dhyan do: `New-Item -Force` **file** par use mat karo, woh content khali kar deta hai. Yahan sirf folder ke liye hai, isliye theek hai.

**Checkpoint:** `uv run pytest` mein `1 passed` dikhe.

---

## Step 7: Sab install aur verify

**Kyun:** `uv sync` `.venv` ko `uv.lock` ke hisaab se exact versions se bharta hai. Yeh step yakeen dilata hai ki sab kuch saath chal raha hai.

```powershell
uv sync
uv run pytest
uv run pre-commit install
uv run pre-commit run --all-files
```

- `uv sync`: environment ko lock file se match karta hai.
- `pre-commit install`: `.git/hooks/pre-commit` file likhta hai. Ab har commit par hooks chalenge.
- `pre-commit run --all-files`: abhi sab files par ek baar chalata hai, taaki pata chale kaun si file pehle se galat hai.

Pehli baar hooks GitHub se download honge, isliye internet chahiye. Windows par line endings (CRLF/LF) badal sakti hain. Agar koi file modify ho, toh woh bas phir se `git add` karo.

**Checkpoint:**
- `pytest`: `1 passed`
- `pre-commit run --all-files`: sab hooks `Passed`

---

## Step 8: Negative test: kya hook sach mein rokta hai?

**Kyun:** Hook ka kaam tab sabit hota hai jab woh kharab code ko **rokta** hai. Pehle galat code se test karo, taaki pata chale ki guard kaam karta hai.

```powershell
Set-Content -Path tests\bad.py -Value "import os`n" -Encoding utf8
git add tests\bad.py
git commit -m "test: bad import"
```

Expected: `ruff-check` fail hoga (`F401 os imported but unused`) aur commit **block** hoga.

Phir saaf karo:
```powershell
git restore --staged tests\bad.py
Remove-Item tests\bad.py
```

**Checkpoint:** Commit fail hua, aur `git status` mein `bad.py` ab nahi dikhti.

> Note: Agar git repo nahi banaya (Step 1 mein skip kiya), toh `git commit` fail karega. Tab is step ko skip karo.

---

## Shortcut keys (VS Code + PowerShell)

### VS Code (Windows defaults)

| Shortcut | Kaam | Kab kaam aata hai |
|---|---|---|
| `Ctrl+Shift+P` | Command Palette | Sab commands yahin se. "Python: Select Interpreter" yahan se |
| `` Ctrl+` `` | Terminal open/close | Uv commands ke liye |
| `Ctrl+Shift+` `` ` `` | Naya terminal | Ek terminal server, doosra tests |
| `Ctrl+P` | File kholo (naam se) | Jaldi file jump |
| `Ctrl+Shift+F` | Poore project mein search | Kisi function ka use dhoondna |
| `Ctrl+Shift+E` | Explorer | File tree |
| `Ctrl+Shift+G` | Source Control | Git changes aur commit |
| `Ctrl+/` | Line comment | Code ko quickly comment karna |
| `Alt+Shift+F` | Document format | Ruff format (extension lagane ke baad) |
| `Ctrl+Shift+M` | Problems panel | Ruff ke errors ek jagah |
| `F5` | Debug/run | Exercise file debug karna |
| `Ctrl+K Ctrl+S` | Keyboard shortcuts | Apne shortcuts badalna |

**VS Code mein do setup:**
1. Extensions (`Ctrl+Shift+X`): **Python** (Microsoft) aur **Ruff** (charliermarsh) install karo.
2. `Ctrl+Shift+P` → "Python: Select Interpreter" → `.venv` wala interpreter chuno (`.venv\Scripts\python.exe`).

### PowerShell (terminal ke andar)

| Shortcut | Kaam |
|---|---|
| `Up` / `Down` arrow | Purane commands yaad karo |
| `Tab` | File/folder name complete karo (dabao do baar toh list) |
| `Ctrl+R` | Command history mein search (PSReadLine) |
| `Ctrl+C` | Chalta hua command rok do |
| `Ctrl+L` | Screen clear |
| `Ctrl+A` / `Ctrl+E` | Line ki shuruat / end par jao |

---

## Common errors aur fix

| Error | Wajah | Fix |
|---|---|---|
| `uv: command not found` | Naya terminal nahi khula | Terminal band karke naya kholo |
| `pytest` exit code 5 | Koi test file nahi | Step 6 karo |
| `ModuleNotFoundError: langgraph` | `uv run` ki jagah seedha `python` chalaya | Hamesha `uv run python file.py` |
| VS Code mein import red line | Interpreter `.venv` nahi | Step: "Select Interpreter" |
| Hook download fail | Internet ya proxy | `uv run pre-commit install-hooks` dobara |
| `.pre-commit-config.yaml` `rev` error | Tag exist nahi karta | `uv run pre-commit autoupdate` |

---

## Hamesha yaad rakhne wale 4 commands

```powershell
uv sync                 # environment ko lock se match karo
uv run python file.py   # project ke Python se chalao
uv run pytest           # tests
uv run ruff check --fix . ; uv run ruff format .   # lint aur format
```
