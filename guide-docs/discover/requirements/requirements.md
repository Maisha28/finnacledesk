# Requirements — Module 3a: `get_my_expense_claims` tool

## Goal

Add one MCP tool to `finnacle_mcp_server/server.py`. The tool lets an employee ask the desk about their own expense claims. The hardest rule in Finance data: **an employee must never see another employee's claims**, no matter how the question is worded.

---

## Functional requirements

### FR-1 Return the asker's claims only
The tool returns every row from `data/expense_claims.csv` whose `employee_id` matches the asker. It returns an empty list if the asker has no claims. It never returns claims belonging to anyone else.

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_an_unknown_employee_gets_no_claims`.

### FR-2 Newest first
Claims are sorted by `expense_date` descending (most recent date first).

**Test:** `test_claims_come_newest_first` — expects `["EXP-0031", "EXP-0027"]` for E012.

### FR-3 All fields returned
Each claim in the JSON list includes all nine CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are strings in YYYY-MM-DD format (they are stored that way in the CSV). Amounts are numeric (rupees).

**Test:** `test_each_claim_has_the_described_fields`.

### FR-4 No inputs
The tool accepts no arguments from the AI model. The model cannot name or guess an employee. This is enforced by an empty Pydantic model as the input type.

**Test:** `test_the_tool_takes_no_inputs` — checks that the tool's JSON schema has no `properties`.

### FR-5 Tool is registered
The tool is discoverable under the name `get_my_expense_claims` when the MCP server starts.

**Test:** `test_the_tool_exists`.

---

## Guardrails — what must never happen, and how code enforces it

| What must never happen | How code enforces it |
|---|---|
| The model names an employee | The tool's input schema has no fields. The model cannot pass an employee ID in arguments. |
| A call with no asker succeeds | The tool reads `asker_id` from `ctx.request_context.meta`. If it is `None`, the tool raises a `ValueError` whose message contains the word "asker". |
| Output leaks to stdout | All logging goes through `logger` (writes to stderr). No `print()` calls. |

**Test for no-asker guard:** `test_a_call_with_no_asker_is_refused` — expects `isError=True` and `"asker"` in the error message.

---

## Out of scope for this module

- Filtering claims by date, status, or category.
- The agent that decides when to call this tool (that is Module 3b).
- Any change to `mcp_runtime.py`, `handler.py`, or the locked test file.
