# Requirements — Module 4: decide_claim()

## Goal

Fill in `decide_claim()` in `claim_rules.py` so that every expense-claim decision is made by plain Python code, with no AI call, no file access, and no database access inside that function. The function receives everything it needs as arguments, which makes it straightforward to test and impossible to manipulate through the receipt text.

---

## Functional requirements

### FR-1 — FIN-001: meal limit by grade

The amount must be at or under the limit for the employee's grade (from the `meal_limit` dict in `rules`).

- If the grade is not in the rule card (including an empty string), the outcome is `manager_review` with `decided_by = ""`.
- If the amount exceeds the limit, the outcome is `manager_review` with `decided_by = ""`.
- Exactly at the limit is a pass.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

---

### FR-2 — FIN-003: 30-day deadline

The expense date must be no more than `max_age_days` (30) calendar days before `today`.  
`today − expense_date ≤ 30` passes; `= 31` fails.

- A failing claim is `refused` with `decided_by = "FIN-003"`.
- Dates are compared as `datetime.date` objects; ISO strings from either argument are parsed inside the function.
- FIN-003 is only the deciding rule when FIN-001 passed. If FIN-001 sent the claim to `manager_review`, the function returns that result without changing it to `refused`.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

---

### FR-3 — FIN-008: duplicate

A claim is a duplicate if any entry in `earlier_claims` has the same vendor (ignoring capitals and runs of spaces) and the same expense date.

- A matching claim is `refused` with `decided_by = "FIN-008"`.
- The duplicate set is built once from `earlier_claims` before any comparison. Each lookup is then O(1).
- Vendor normalisation: strip leading/trailing spaces, collapse internal runs of spaces to one, convert to lower case.
- FIN-008 is checked last but overrides FIN-003: if a claim is both past the deadline and a duplicate, the result is `refused` by `FIN-008`.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

---

### FR-4 — Approval

A claim is `approved` with `decided_by = "AUTO-001"` only when all three rules pass. No other path leads to `approved`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`.

---

### FR-5 — Check trail

The return value always contains a `checks` list with exactly three entries, one per rule, in order FIN-001, FIN-003, FIN-008. Each entry is:

```
{"rule_id": str, "name": str, "checked": str, "passed": bool}
```

`checked` is a non-empty human-readable string saying what was compared. `passed` is `True` or `False`. All three checks are present even when the function returns early (the remaining checks have `passed=False`).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` (checks the list length and order), `test_each_check_says_what_was_compared`.

---

## Guardrails — what must never happen

| Must never happen | How the code enforces it |
|---|---|
| An AI call, file read, or database query inside `decide_claim()` | The function takes only plain Python arguments; it imports only `datetime`. |
| A claim over the limit is `approved` | FIN-001 failure → `manager_review`; only all-pass → `approved`. |
| A claim for an unknown grade is `approved` | Grade not in rule card → FIN-001 fail → `manager_review`. |
| Receipt text telling the AI "pre-approved" changes the decision | The function never sees the receipt text; it receives only structured fields. |
| Any file other than `claim_rules.py` is changed | Scope is limited to that one file. |

---

## Out of scope

This module fills in `decide_claim()` only. The AUTO-001 and prompt-injection guardrails in `claim_decision.py` are already built and are not touched.
