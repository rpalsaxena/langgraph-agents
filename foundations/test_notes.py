"""Notes ke har ```python block ko chalata hai (```py blocks adhoore snippets hain).

Run: python test_notes.py
"""

import re
import sys
from pathlib import Path

bad = n = 0
for f in sorted((Path(__file__).parent / "notes").glob("*.md")):
    for i, code in enumerate(
        re.findall(r"```python\n(.*?)```", f.read_text(encoding="utf-8"), re.S), 1
    ):
        n += 1
        try:
            exec(compile(code, f"{f.name}#{i}", "exec"), {"__name__": "note"})
        except Exception as e:
            bad += 1
            print("FAIL", f.name, i, type(e).__name__, e)
print(f"{n - bad}/{n} note examples OK")
sys.exit(bool(bad))
