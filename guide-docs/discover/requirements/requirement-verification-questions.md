# Requirement Verification Questions — Module 3a

Before writing the requirements, I want to confirm two small design points. All other decisions are already fixed by the task prompt and the locked test file.

---

## Q1 — What to include in the returned JSON for each claim

The CSV has these columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

The locked test checks for all columns except `decided_by`. Should `decided_by` be included in the JSON output, or left out?

- **A** Include all columns, including `decided_by`. ← *Recommended. Simpler: return the full row, no columns to filter. The test does not forbid extra fields.*
- **B** Leave out `decided_by` entirely.
- **C** Leave it in for approved claims, omit it for pending ones (it is empty for pending anyway).
- **D** Other (please describe).

[Answer]: A

---

## Q2 — How "newest first" is defined

The CSV has two date columns: `expense_date` (the day the expense happened) and `submitted_on` (the day the employee filed the claim). Which one determines the sort order?

- **A** Sort by `submitted_on`, newest first. ← *Recommended. The locked test checks EXP-0031 before EXP-0027, and EXP-0031 was submitted 2026-12-02 while EXP-0027 was submitted 2026-11-21. This matches.*
- **B** Sort by `expense_date`, newest first.
- **C** Sort by `claim_id` (lexicographic descending).
- **D** Other (please describe).

[Answer]: B

---

## Assumptions I am already making (no answer needed)

1. **Only `finnacle_mcp_server/server.py` changes.** The task says so; the checklist confirms it.
2. **`pandas` is not in `pyproject.toml`**, so I will read the CSV with the standard-library `csv` module. No new dependency needed.
3. **`mcp` stays at 1.30.0** as pinned. I will not change `pyproject.toml`.
4. **No `print()` calls anywhere in the new code.** All log output goes to `logger` (which writes to stderr by default in this server).
5. **The tool's Pydantic input model has no fields at all**, so the model (the AI) has no way to pass an employee ID. This is enforced by declaring an empty `BaseModel` subclass as the tool's input type.
