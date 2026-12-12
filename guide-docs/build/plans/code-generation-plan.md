# Code Generation Plan — Module 1: The Gemini Call

One file to write: the body of `call_gemini()` in `gemini_client.py`.
Tick each checkbox as it is completed.

---

## Steps

- [x] **Step 1 — Record start time**
  Add `start = time.time()` as the first line of the body.
  (`time` is already imported at the top of the file.)

- [x] **Step 2 — Define the inner retry helper `_attempt()`**
  Inside `call_gemini()`, define:
  ```python
  @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)
  def _attempt():
      client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
      return client.models.generate_content(
          model=MODEL_NAME,
          contents=message_text,
          config=types.GenerateContentConfig(system_instruction=system_instruction),
      )
  ```
  `reraise=True` means tenacity re-raises the original exception after 3 failures (instead of wrapping it), so the `except Exception` in Step 3 always sees a plain exception, not a tenacity type.

- [x] **Step 3 — Call `_attempt()`, convert any failure to `GeminiAPIError`**
  ```python
  try:
      response = _attempt()
  except Exception as exc:
      raise GeminiAPIError(f"Gemini failed after 3 attempts: {exc}") from exc
  ```

- [x] **Step 4 — Read the reply text**
  ```python
  reply = response.text if response.text else ""
  ```
  `response.text` is `None` when Gemini returns no candidates; the `if` turns that into `""` (FR-1, Q1-A).

- [x] **Step 5 — Read the real token counts**
  ```python
  meta = response.usage_metadata
  usage = {
      "input_tokens":  meta.prompt_token_count,
      "output_tokens": meta.candidates_token_count,
      "total_tokens":  meta.total_token_count,
  }
  ```
  Read directly from the response object; never estimated (G-1).

- [x] **Step 6 — Compute duration and return**
  ```python
  duration = time.time() - start
  return {"reply": reply, "usage_metadata": usage, "duration": duration}
  ```

---

## What is NOT in this plan
- No changes to any other file.
- No new imports (all needed: `os`, `time`, `genai`, `types`, `retry`, `stop_after_attempt`, `wait_exponential` are already imported at the top of `gemini_client.py`).
- No logging of the API key.
