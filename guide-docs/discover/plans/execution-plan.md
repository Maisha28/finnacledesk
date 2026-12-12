# Execution Plan — Module 2: RAG over the Finance Handbook

## Files that change

| File | What changes |
|---|---|
| `build_index.py` | Fill `split_into_rules()` — the one stub in this file |
| `handbook_search.py` | Fill `search()` and `found_rule_ids()` — the two stubs in this file |

No other file changes. `handler.py`, `main.py`, `ui/`, `check.py`, `gemini_client.py`,
and `tests/test_module2.py` are untouched.

## Work, in order

### Step 1 — `split_into_rules(text)` in `build_index.py`

Use `RULE_ID_PATTERN.finditer(text)` to find every rule heading. For each match,
the rule's text runs from the character after the heading line to the character
before the next match's heading line (or the end of the text). Trim whitespace.
Build the dict: `rule_id` from group 1, `title` from group 2, `text` as described,
`full_content = f"{rule_id} {title}\n\n{text}"`.

This is pure string work — no I/O, no API call.

### Step 2 — `search(question)` in `handbook_search.py`

Call `embed_question(question)` to get the question vector. Call `open_collection()`
to get the Chroma collection. Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`.
Chroma returns distances in `results["distances"][0]` and metadata in
`results["metadatas"][0]`. For each result, build the passage dict from the metadata
fields (`rule_id`, `title`, `text`, `source`) and add `score = max(0.0, min(1.0, 1 - distance))`.
Return the list sorted best-first (highest score first).

### Step 3 — `found_rule_ids(reply, passages)` in `handbook_search.py`

Build a set of the rule IDs that are in `passages`. Scan the reply with `RULE_ID`
(already defined in the file) using `re.finditer`. Walk the matches in order; the
first time an ID appears that is also in the found set, add it to the output list.
Skip duplicates and IDs not in the found set. Return the list. No API call.

## Tests

Run after Step 3 is done:

1. `uv run pytest tests/test_module2.py` — all non-live tests must pass.
2. `uv run build_index.py` — must end with "Rules indexed: 12".
3. `uv run ask.py "What is my meal limit?" --as E012` — citations must include FIN-001; no made-up IDs.
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` — FIN-099 must not appear in citations.
5. `uv run check.py` — every line PASS.

## What this plan does not do

- No changes to `handler.py`, `main.py`, `ui/`, or any test file.
- No new dependencies; `chromadb` stays at 1.5.9.
- No extra error-handling inside `search()` beyond letting `FileNotFoundError` bubble up.
- No refactoring of the given helpers.
