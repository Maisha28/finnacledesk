# Execution Plan — Module 3a: `get_my_expense_claims` tool

## File changes

### Change 1 — `finnacle_mcp_server/server.py` (the only application file that changes)

Add the `get_my_expense_claims` tool below the comment line that marks Module 3a's insertion point. Specifically:

1. Add one import at the top of the file: `import csv` and `from pathlib import Path` (standard library, no new dependency).
2. Add an empty Pydantic model `GetMyExpenseClaimsInput` with no fields — this is what prevents the AI model from passing an employee ID.
3. Add the `@mcp.tool()` function `get_my_expense_claims` with:
   - `ctx: Context` as its only parameter (the MCP framework injects this; it is not an AI-visible input)
   - A docstring written for the AI model describing the return format
   - Logic that reads `asker_id` from `ctx.request_context.meta` and raises `ValueError` if absent
   - CSV reading with `csv.DictReader`, filtering by `employee_id`, sorting by `expense_date` descending, casting `amount` to `int`
   - Returns a JSON string (same pattern as `search_handbook`)

No other file changes. `mcp_runtime.py`, `handler.py`, `tests/test_module3a.py`, `pyproject.toml`, and all data files stay exactly as they are.

## Tests

The locked file `tests/test_module3a.py` covers all six requirements. No extra test file is needed for this module.

## What this plan does not do

- Does not add filtering by date, status, or category.
- Does not build the Module 3b agent.
- Does not change any pinned dependency version.
- Does not add `pandas` or any other new library.
