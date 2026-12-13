# Requirements — Module 2: RAG over the Finance Handbook

## Goal

FinnacleDesk answers Finance questions from the FinWorks handbook instead of from
Gemini's memory. Every answer cites only handbook rules the search actually found,
so the Finance team can verify each source. A rule ID Gemini invents (e.g. FIN-099)
must never appear as a citation.

---

## Functional requirements

### FR-1 Split the handbook into rules
`split_into_rules(text)` in `build_index.py` splits the cleaned handbook text into
exactly one passage per rule, using the given `RULE_ID_PATTERN`. Each passage is a
dict with `rule_id`, `title`, `text` (from the end of the heading to the start of
the next heading, whitespace trimmed), and `full_content = f"{rule_id} {title}\n\n{text}"`.
No rule's text may contain the next rule's heading.

**Test:** `test_the_handbook_splits_into_its_12_rules` and
`test_each_rule_has_its_id_title_and_text` in `tests/test_module2.py`.

### FR-2 Search by meaning
`search(question)` in `handbook_search.py` embeds the question with the given
`embed_question()`, queries the given `open_collection()`, and returns the `TOP_K`
closest passages, best first. Each passage dict contains `rule_id`, `title`, `text`,
`source`, and `score` (1 minus the cosine distance Chroma returns, clamped to [0, 1]).
If the index is missing, `open_collection()` raises `FileNotFoundError` with the
message `"The handbook index is missing. Please run: uv run build_index.py"`;
`search()` lets that exception bubble up unchanged — `handler.py` already handles it.

**Test:** `test_the_closest_rule_comes_first` and
`test_passages_are_best_first_with_all_their_fields` in `tests/test_module2.py`.

### FR-3 Filter citations to only found rules
`found_rule_ids(reply, passages)` in `handbook_search.py` scans the reply text for
rule IDs (pattern `[A-Z]+-\d{3}`), keeps only those whose `rule_id` appears in
`passages`, and returns them in the order they first appear in the reply. No ID
appears twice. No AI call is made.

**Test:** `test_only_rule_ids_the_search_found_are_kept` and
`test_a_made_up_rule_is_never_shown_as_a_source` in `tests/test_module2.py`.

---

## Guardrails (what must never happen)

| What must never happen | How the code prevents it |
|---|---|
| A made-up rule ID appears as a citation | `found_rule_ids()` checks every ID against `passages` before returning it |
| One rule's text swallows the next rule | `split_into_rules()` ends each rule's text at the next `RULE_ID_PATTERN` match |
| A key is printed or logged | No `.env` file is opened, read or printed anywhere in the three functions |

---

## Decisions from requirement verification

- **Q1 (missing index):** `search()` lets `FileNotFoundError` bubble up (answer A).
- **Q2 (duplicate IDs):** `found_rule_ids()` returns each ID once, at its first mention (answer A).
