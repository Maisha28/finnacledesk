# Requirement Verification Questions — Module 1

Fill in an `[Answer]:` line under each question. I will wait for all answers before writing the requirements.

---

## Q1 — What should `call_gemini()` return when Gemini's response has no text?

The docstring says return `""` for `reply` if there is no text. I plan to follow that.  
The question is whether an empty reply should still be a success (return the dict with `reply: ""`), or whether it should be treated as an error and cause a retry.

- **A** Return the dict with `reply: ""` — the caller (handler.py) decides what to do with it. ← *my recommendation: simpler, and handler.py already handles empty text gracefully*
- **B** Treat an empty reply as an error and retry.
- **C** Raise `GeminiAPIError` immediately (no retry).
- **D** Other (please describe).

[Answer]:

---

## Q2 — Which exceptions should trigger a retry?

Tenacity retries on any exception by default. The prompt says "when Gemini is busy", which suggests network/server errors. I could retry on **any** exception, or only on specific ones.

- **A** Retry on any exception (simplest, matches what the locked test uses: it raises `RuntimeError`). ← *my recommendation: the locked test uses `RuntimeError`, so "any exception" is the only choice that makes the test pass*
- **B** Retry only on `google.api_core.exceptions.ServiceUnavailable` / `ResourceExhausted`.
- **C** Retry on any `Exception` except `GeminiAPIError` itself.
- **D** Other (please describe).

[Answer]:

---

## Q3 — Where does the retry decorator go?

The docstring describes retry behaviour inside the function body. Tenacity can be applied as a decorator **or** called manually inside the function. The `@traceable` line must stay above `call_gemini()` and must not move.

- **A** Apply the retry decorator directly to an **inner** helper function defined inside `call_gemini()`, so `@traceable` stays on the outer function. The outer function starts the timer, calls the helper (which retries), reads the result, and returns it. ← *my recommendation: keeps `@traceable` untouched and measures total wall-clock time including retries*
- **B** Call `tenacity.Retrying` manually inside the body (no decorator on the helper).
- **C** Put the `@retry` decorator between `@traceable` and `def call_gemini` (adds a second decorator to the same function).
- **D** Other (please describe).

[Answer]:

---

## Assumptions I am making (please correct any that are wrong)

1. **`MODEL_NAME = "gemini-3.5-flash-lite"`** is intentional, even though the public name today is `gemini-1.5-flash-lite`. I will keep it exactly as given; the tests use it and do not validate the string against a live API.
2. **`duration`** is wall-clock seconds as a `float` (from `time.time()` before and after the call). The test only checks `isinstance(duration, (int, float)) and duration >= 0`, so this is safe.
3. **LangSmith tracing is disabled during tests** (confirmed in `conftest.py`: `os.environ["LANGSMITH_TRACING"] = "false"`), so I do not need to worry about the `@traceable` decorator during the test run.
4. **I will not change `pyproject.toml`** unless a version check on PyPI shows a pinned version is broken. I will check before writing the requirements.
