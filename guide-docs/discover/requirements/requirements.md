# Requirements — Module 1: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that FinnacleDesk can send a question to Gemini, get a reply with real token counts, and handle failures gracefully.

---

## Functional requirements

### FR-1 — One question in, one answer out
`call_gemini()` sends `message_text` to Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.  
It returns a dict with three keys:
- `reply`: the response text, or `""` if Gemini returns nothing.
- `usage_metadata`: `{"input_tokens": <int>, "output_tokens": <int>, "total_tokens": <int>}`, read from the response's `usage_metadata.prompt_token_count`, `candidates_token_count`, and `total_token_count`. Never estimated or invented.
- `duration`: wall-clock seconds as a `float`, including any retries.

**Tested by:** `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`, `test_it_sends_the_question_and_the_instruction`, `test_it_reports_how_long_the_call_took`.

### FR-2 — Retry on failure, give up after three attempts
If the Gemini call raises any exception, the function tries again. It makes at most **3 attempts in total**, waiting a little longer between each one (tenacity `stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`). If all three fail, it raises `GeminiAPIError` with a short message.

The retry decorator is placed on an **inner helper function** inside `call_gemini()`, so the given `@traceable` decorator on the outer function stays untouched.

**Tested by:** `test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`.

### FR-3 — Key stays in `.env`
`GEMINI_API_KEY` is read with `os.getenv("GEMINI_API_KEY")` and never printed, logged, or written into any file.

**Tested by:** key-check command at Finish (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`).

---

## Guardrails (what must never happen)

| # | Never | How the code enforces it |
|---|---|---|
| G-1 | Invent token counts | Read only from `response.usage_metadata`; no fallbacks or estimates |
| G-2 | Expose the API key | Only `os.getenv()`; no prints, logs, or file writes |
| G-3 | Make more than 3 Gemini calls per user message | `stop_after_attempt(3)` hard limit |
| G-4 | Change the given files | Only `gemini_client.py` body is written; all other files are read-only |

---

## Scope
One file changes: `gemini_client.py` (the body of `call_gemini()` only). No other application file is touched.
