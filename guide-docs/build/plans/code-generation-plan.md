# Code Generation Plan — Module 3a: `get_my_expense_claims` tool

All changes are in one file: `finnacle_mcp_server/server.py`.

## Steps

- [ ] **Step 1 — Add standard-library imports**
  Add `import csv` and `from pathlib import Path` near the top of `server.py`, after the existing imports. These are part of Python's standard library, so no new dependency is needed.

- [ ] **Step 2 — Add the empty input model**
  Add a Pydantic model class with no fields:
  ```python
  class GetMyExpenseClaimsInput(BaseModel):
      """No fields: the model (the AI) has no way to name an employee."""
  ```
  `BaseModel` is already imported. An empty model produces a JSON schema with no `properties`, which is exactly what `test_the_tool_takes_no_inputs` checks.

- [ ] **Step 3 — Add the tool function with its docstring**
  Decorate with `@mcp.tool()` and name it `get_my_expense_claims`. Its only parameter is `ctx: Context`. Write the docstring for the AI model:
  - States it takes no input.
  - Describes the return: a JSON list of the caller's expense claims, newest first.
  - Lists every field and its format: `claim_id` (string), `employee_id` (string), `expense_date` (YYYY-MM-DD), `vendor` (string), `category` (string), `amount` (integer, rupees), `status` (string), `decided_by` (string, empty if pending), `submitted_on` (YYYY-MM-DD).

- [ ] **Step 4 — Read the asker from `_meta` and guard against missing asker**
  Inside the function:
  ```python
  asker_id = getattr(ctx.request_context.meta, "asker_id", None)
  if not asker_id:
      raise ValueError("No asker_id in request meta: cannot identify who is asking.")
  ```
  `getattr` on an object (not a dict) is what the rules require. The error message contains "asker" so `test_a_call_with_no_asker_is_refused` finds it.

- [ ] **Step 5 — Read the CSV, filter, sort, cast amount**
  Use `csv.DictReader` to read `data/expense_claims.csv` relative to the project root (use `Path(__file__).parent.parent / "data" / "expense_claims.csv"`). Filter rows where `row["employee_id"] == asker_id`. Sort by `row["expense_date"]` descending (string sort works because dates are YYYY-MM-DD). Cast `row["amount"]` to `int`.

- [ ] **Step 6 — Log and return JSON**
  Log at INFO level to `logger` (stderr only — no `print`). Return `json.dumps(claims, ensure_ascii=False)`, matching the pattern of `search_handbook`.

## Checklist against the Code generation plan checklist

- Asker read with `getattr(ctx.request_context.meta, "asker_id", None)` — covered in Step 4.
- Empty Pydantic model enforces no inputs — covered in Step 2.
- Docstring describes return value, every field and format, and states no input — covered in Step 3.
- No `print()` anywhere; all logging via `logger` — covered in Step 6.
- `mcp` stays at 1.30.0; `pyproject.toml` is not touched — no step changes it.
