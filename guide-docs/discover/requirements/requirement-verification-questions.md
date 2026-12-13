# Requirement verification questions — Module 4

These questions cover the few points the docstring and tests leave open.
My recommended answer is marked ★. Fill in `[Answer]:` for each one, then I will write the requirements.

---

**Q1 — Rule order when two rules fail at once**

The docstring says duplicate (FIN-008) wins over deadline (FIN-003).
The test `test_a_duplicate_wins_over_the_deadline` confirms this.
When both FIN-001 (over the limit) and FIN-003 (too old) fail on the same claim, which result should come back?

A. `refused` by FIN-003 (deadline checked first)
B. `refused` by FIN-001 (limit checked first)
C. ★ `manager_review` — because over-limit is not a refusal, it escalates; FIN-003 refusal would then never apply to a manager_review claim
D. Other (please describe)

*Why C:* The docstring says over-limit → `manager_review` and past-deadline → `refused`. If we check in the stated order (FIN-001, FIN-003, FIN-008), an over-limit claim returns `manager_review` before FIN-003 is ever the deciding rule. That is consistent with "anything not clearly fine goes to a person".

[Answer]:C

---

**Q2 — What `expense_date` looks like in `earlier_claims`**

`claim_decision.py` feeds `claims_store.get_claims_for()` as `earlier_claims`. Each row has `expense_date` as a string (e.g. `"2026-12-07"`). Should `decide_claim()` parse those strings to `datetime.date` for the duplicate check, or will they always arrive already as `datetime.date` objects?

A. ★ Parse the string inside `decide_claim()` — the store always writes ISO strings, the function should be defensive
B. Assume they are already `datetime.date` objects — `claim_decision.py` will convert them
C. It doesn't matter; just compare them as strings since format is always consistent
D. Other (please describe)

*Why A:* The store writes ISO strings (`"2026-12-07"`). The rule says "compare dates as dates", so parse them. This keeps the function safe regardless of what the caller passes.

[Answer]:A

---

**Q3 — The `expense_date` in the new `claim` dict**

Same question for the incoming claim: `claim["expense_date"]` is always an ISO string from the waiting-claim store. Should `decide_claim()` parse it, or expect a `datetime.date`?

A. ★ Parse the string — same reason as Q2; the function owns the conversion
B. Expect a `datetime.date` — `claim_decision.py` will convert before calling
C. Other (please describe)

[Answer]:A

---

**Assumptions I am making (please correct me if any are wrong)**

1. **Rule order is FIN-001 → FIN-003 → FIN-008**, exactly as the docstring lists them. The test `test_a_claim_that_passes_all_three_rules_is_approved` confirms the checks list must be in that order.

2. **FIN-008 always produces a refusal, never manager_review.** The test `test_a_duplicate_is_refused_by_fin_008` and the docstring both say `"refused"`.

3. **An unknown grade (empty string or not in the rule card) goes to `manager_review`**, not a refusal. The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

4. **All three checks are always returned**, even when the function refuses early. The test `test_a_claim_that_passes_all_three_rules_is_approved` checks that exactly three checks are present. Early-return cases need to include the remaining checks with `passed=False`.

5. **The `checked` field is a human-readable string** comparing the two values (e.g. `"₹2600 against the limit ₹2500"`). The test `test_each_check_says_what_was_compared` only requires that `checked` is non-empty and `passed` is a bool — the exact wording is mine to choose.

6. **No change to any other file.** Only `claim_rules.py` changes.

