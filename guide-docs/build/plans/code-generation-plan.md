# Code generation plan — Module 4

One function, one file. Steps are in the order I will write them.

---

- [x] **Step 1 — Parse the claim's expense date**

  Convert `claim["expense_date"]` from an ISO string (`"2026-12-07"`) to a `datetime.date`
  using `date.fromisoformat()`. This is the date we will compare against `today` and against
  the duplicate set.

  *Why:* The rule says compare dates as `datetime.date`, never as text. The store writes ISO
  strings, so the function must parse them itself.

---

- [x] **Step 2 — Build the duplicate set from earlier_claims**

  Walk `earlier_claims` once and build a `set` of `(normalised_vendor, expense_date)` tuples,
  where `expense_date` is a `datetime.date` and `normalised_vendor` is the vendor string
  lower-cased with leading/trailing spaces stripped and internal runs of spaces collapsed to one.

  Use a helper `_norm(vendor)` for normalisation — one line of `re.sub` — so it is called
  consistently in both the set-build and the later lookup.

  *Why:* Building the set once means every duplicate check is a single `in` lookup regardless
  of how many earlier claims there are. The docstring requires this structure.

---

- [x] **Step 3 — FIN-001: check the meal limit**

  Look up `rules["meal_limit"].get(str(claim["grade"]))`.

  - If the grade is not in the dict (returns `None`): `passed = False`, `checked` says
    "grade {grade} has no limit on the rule card".
  - Otherwise: `passed = (amount <= limit)`, `checked` says
    `"₹{amount:,} against the limit ₹{limit:,} for grade {grade}"`.

  Append the check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": ..., "passed": ...}`.

  If `passed` is `False` → set `decision = "manager_review"`, `decided_by = ""`.

  *Why:* Unknown grade and over-limit both mean "not clearly fine", so both → `manager_review`.

---

- [x] **Step 4 — FIN-003: check the deadline**

  Compute `age = (today - expense_date).days`.

  - `passed = (age <= rules["max_age_days"])`.
  - `checked` says `"{age} days old (limit {max_age_days})"`.

  Append the check dict: `{"rule_id": "FIN-003", "name": "30-day filing deadline", ...}`.

  If `passed` is `False` and the current decision is not already `manager_review` →
  set `decision = "refused"`, `decided_by = "FIN-003"`.

  *Why:* FIN-003 refuses a claim, but only when FIN-001 didn't already escalate it. If
  FIN-001 sent the claim to `manager_review`, we keep that — a manager should still see it.

---

- [x] **Step 5 — FIN-008: check for a duplicate**

  Compute `key = (_norm(claim["vendor"]), expense_date)` and test `key in seen`.

  - `passed = (key not in seen)`.
  - `checked` says `"vendor '{vendor}' on {expense_date}"`.

  Append the check dict: `{"rule_id": "FIN-008", "name": "No duplicate claim", ...}`.

  If `passed` is `False` → **override** whatever decision we have so far:
  set `decision = "refused"`, `decided_by = "FIN-008"`.

  *Why:* The docstring says FIN-008 wins over FIN-003. Overriding unconditionally achieves
  that without a special case.

---

- [x] **Step 6 — Set final decision if all rules passed**

  If `decision` is still the initial placeholder (i.e. it was never changed by any rule) →
  set `decision = "approved"`, `decided_by = "AUTO-001"`.

  *Why:* `approved` is only reached when every rule passed; this is the last step, so it is
  safe to set it here.

---

- [x] **Step 7 — Return the result**

  Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

---

## Shape of the return value (for reference)

```python
{
    "decision":   "approved" | "refused" | "manager_review",
    "decided_by": "AUTO-001" | "FIN-003" | "FIN-008" | "",
    "checks": [
        {"rule_id": "FIN-001", "name": "Meal limit for grade",   "checked": "...", "passed": True/False},
        {"rule_id": "FIN-003", "name": "30-day filing deadline",  "checked": "...", "passed": True/False},
        {"rule_id": "FIN-008", "name": "No duplicate claim",      "checked": "...", "passed": True/False},
    ]
}
```
