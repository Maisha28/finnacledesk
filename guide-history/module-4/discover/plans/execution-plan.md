# Execution plan — Module 4

## Files to change

1. **`claim_rules.py`** — fill in `decide_claim()` with the three rules.

That is the only file changed in this module.

---

## Tests to run

1. **`uv run pytest tests/test_module4.py`** — the eleven locked tests for `decide_claim()`.
2. **`uv run pytest`** — all tests, including the earlier modules'.
3. **`uv run ask.py --receipt receipts/RC-14.png --as E012`** then **`uv run ask.py "Yes, file it" --as E012`** — file a claim through the chat page, expecting `Approved automatically (AUTO-001)`. RC-14 is used because RC-01 is reserved for the student's own done checks.
4. **`uv run check.py`** — every project check passes.

---

## What I will not do

- I will not change any file other than `claim_rules.py`.
- I will not change the locked test file `tests/test_module4.py`.
- I will not change `claim_decision.py`, `claims_store.py`, or any other given file.
- I will not add AUTO-001 or prompt-injection logic to `decide_claim()` — that layer is already in `claim_decision.py`.
- I will not build anything beyond what the requirements describe. If I think of something useful to add, I will suggest it in one line at Finish instead of building it now.
