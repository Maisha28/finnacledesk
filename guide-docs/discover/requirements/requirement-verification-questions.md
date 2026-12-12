# Requirement Verification Questions — Module 2

These two questions are the only ones where your answer changes what I build.
Everything else is fixed by the given code and the locked tests.

---

## Q1: What should `search()` return when the handbook index does not exist?

The function calls `open_collection()`, which raises `FileNotFoundError` if the
`chroma_data/` folder is missing. Should `search()` let that error bubble up to
`handler.py` (which already catches it and continues without passages), or should
it catch the error itself and return an empty list?

- **A** Let the `FileNotFoundError` bubble up. `handler.py` catches it. *(recommended — keeps
  the error visible and matches the pattern already in `handler.py`.)*
- **B** Catch it inside `search()` and return `[]`.
- **C** Catch it and log a warning, then return `[]`.
- **D** Other (please describe).

[Answer]:A

---

## Q2: `found_rule_ids()` — what order should duplicate mentions use?

The docstring says "in the order the reply first names them." If a rule ID appears
more than once in the reply (e.g. FIN-001 … FIN-001 … FIN-003), the list should
contain it only once, at the position of its *first* mention. Is that your expectation?

- **A** Yes — each ID appears at most once, at its first mention. *(recommended — matches
  the locked test: `"FIN-001"` appears twice but is expected once.)*
- **B** Include it every time it appears (duplicates allowed).
- **C** Sort alphabetically instead of by first mention.
- **D** Other (please describe).

[Answer]:A

---

## Assumptions I am making (no answer needed)

1. **12 rules, no gaps:** The handbook has exactly 12 rules. `RULE_ID_PATTERN` finds
   them all; I count on the saved handbook to match the locked test's assertion of 12.

2. **Score clamped to [0, 1]:** Chroma's cosine distance is already in [0, 1] for
   normalised embeddings, so `score = max(0.0, min(1.0, 1 - distance))` is safe.

3. **`full_content` format:** The test asserts `full_content.startswith("FIN-001 Meals")`,
   so the format is `f"{rule_id} {title}\n\n{text}"` — no extra markup.

4. **Only the three stubs change:** `handler.py`, `main.py`, `ui/`, and the locked test
   file are untouched. No new dependencies are added.
