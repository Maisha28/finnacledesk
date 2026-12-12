# Execution Plan — Module 1: The Gemini Call

## Files that change
| File | What changes |
|---|---|
| `gemini_client.py` | Body of `call_gemini()` only — everything else in the file stays as-is |

## Files that do NOT change
`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, `pyproject.toml`, `tests/conftest.py`.

---

## Units of work (in order)

### Unit 1 — Write the body of `call_gemini()`
1. Record the start time with `time.time()`.
2. Define an inner helper `_attempt()` decorated with tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=False)`. The helper creates `genai.Client`, calls `client.models.generate_content(...)`, and returns the raw response object.
   - `reraise=False` means tenacity wraps the last exception in its own type; we catch that and raise `GeminiAPIError` ourselves, which is what the tests expect.
   - Actually: use `reraise=True` so the original exception propagates, then wrap the whole call in a `try/except Exception` to convert it to `GeminiAPIError`. This is simpler and matches the test (`pytest.raises(GeminiAPIError)`).
3. Call `_attempt()` inside a `try/except Exception`: on success read the response; on failure raise `GeminiAPIError("Gemini failed after 3 attempts")`.
4. Read `reply` from `response.text` (default `""`).
5. Read the three token counts from `response.usage_metadata`.
6. Compute `duration = time.time() - start`.
7. Return the dict.

### Unit 2 — Verify with the locked tests
Run `uv run pytest tests/test_module1.py` and confirm all non-live tests pass.

### Unit 3 — Verify with ask.py and check.py
Run `uv run ask.py "What is FinnacleDesk?" --as E012` and confirm reply + non-zero token counts.  
Run `uv run check.py` and confirm every line is PASS.

---

## What we will NOT do
- No changes to any given file.
- No new dependencies (tenacity is already in `pyproject.toml`).
- No conversation history, image handling, or streaming (later modules).
