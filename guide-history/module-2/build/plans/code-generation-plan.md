# Code Generation Plan — Module 2: RAG over the Finance Handbook

---

## File 1: `build_index.py` — fill `split_into_rules()`

- [x] **CGP-1** Call `RULE_ID_PATTERN.finditer(text)` to collect all heading matches into a list.
- [x] **CGP-2** Loop over the matches by index. For each match:
  - `rule_id` = `match.group(1)` (e.g. `"FIN-001"`)
  - `title`   = `match.group(2)` (e.g. `"Meals"`)
  - text start = the character position after the end of the heading line (`match.end()`)
  - text end   = the start of the next match's heading line, or `len(text)` for the last rule
- [x] **CGP-3** Slice `text[text_start:text_end]` and `.strip()` it — that is the rule's `text`.
- [x] **CGP-4** Build `full_content = f"{rule_id} {title}\n\n{text}"`.
- [x] **CGP-5** Append `{"rule_id": rule_id, "title": title, "text": text, "full_content": full_content}` to the result list and return it.

---

## File 2: `handbook_search.py` — fill `search()`

- [x] **CGP-6** Call `vector = embed_question(question)` to get the question's embedding.
- [x] **CGP-7** Call `collection = open_collection()` — let any `FileNotFoundError` bubble up.
- [x] **CGP-8** Call `results = collection.query(query_embeddings=[vector], n_results=TOP_K)`.
- [x] **CGP-9** Zip `results["distances"][0]` with `results["metadatas"][0]`. For each pair, build the passage dict:
  - copy `rule_id`, `title`, `text`, `source` from the metadata
  - `score = max(0.0, min(1.0, 1 - distance))`
- [x] **CGP-10** Sort the passages by `score` descending and return the list.

---

## File 2: `handbook_search.py` — fill `found_rule_ids()`

- [x] **CGP-11** Build `found = {p["rule_id"] for p in passages}` — the set of IDs the search returned.
- [x] **CGP-12** Use `RULE_ID.finditer(reply)` to walk every ID mention in the reply, in order.
- [x] **CGP-13** For each match: if the ID is in `found` and not already in the output list, append it.
- [x] **CGP-14** Return the output list (each ID at most once, in first-mention order, no AI call).

---

## Checklist against module-2.md

- `split_into_rules()` uses `RULE_ID_PATTERN` ✓ (CGP-1)
- Each rule's text stops at the next heading ✓ (CGP-2 / CGP-3)
- `search()` uses `embed_question()` and `open_collection()` ✓ (CGP-6 / CGP-7)
- Score is `1 - cosine distance` ✓ (CGP-9)
- `found_rule_ids()` keeps only IDs in the search's passages, first-mention order ✓ (CGP-11 to CGP-14)
