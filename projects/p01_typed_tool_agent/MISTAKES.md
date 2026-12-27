1. I declared `order_id` as a plain `str`, but I wanted its default to be `None`. A `str` can't be `None`, so the type had to be `str | None`. I missed the union. Lesson: if a field can be empty, its type must say so. In Spike, the data will come from a real order system, and it can be empty or wrong. So I have to decide the type of every field carefully, not just the happy path.

2. The name of a tool function did not match its import, so the import failed. Lesson: a name in the definition and the name in the import must be exactly the same. A small mismatch breaks the whole module.

3. I put a function call in a type position, where only a type belongs. The import failed before any test ran. Lesson: a type annotation describes what a value is. It is never a value or an action.

4. My memory test built a new agent on every call and also gave the order ID again in the second question. So it passed even though memory was not being tested. Lesson: a test must isolate the one behavior it checks. Any hint that does the work for the code makes the test pass for the wrong reason.

5. The linter passed while a test key had a typo. Only the test run caught it. Lesson: a linter checks style and form, not whether the behavior is right. Passing lint is not proof that the code works.
