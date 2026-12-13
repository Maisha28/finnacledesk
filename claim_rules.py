"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _norm(vendor: str) -> str:
    """Lower-case, strip edges, collapse internal spaces — used for duplicate matching."""
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1 — parse the claim's expense date
    expense_date = date.fromisoformat(claim["expense_date"])

    # Step 2 — build the duplicate set once from earlier_claims
    seen: set[tuple[str, date]] = set()
    for ec in earlier_claims:
        ec_date = ec["expense_date"]
        if not isinstance(ec_date, date):
            ec_date = date.fromisoformat(ec_date)
        seen.add((_norm(ec["vendor"]), ec_date))

    checks: list[dict] = []
    decision = "_pending"
    decided_by = ""

    # Step 3 — FIN-001: meal limit by grade
    grade = str(claim.get("grade") or "")
    amount = float(claim["amount"])
    limit = rules["meal_limit"].get(grade)
    if limit is None:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no limit on the rule card"
    else:
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.0f} against the limit ₹{limit:,.0f} for grade {grade}"
    checks.append({"rule_id": "FIN-001", "name": "Meal limit for grade",
                   "checked": fin001_checked, "passed": fin001_passed})
    if not fin001_passed:
        decision, decided_by = "manager_review", ""

    # Step 4 — FIN-003: 30-day deadline
    max_age = rules["max_age_days"]
    age = (today - expense_date).days
    fin003_passed = age <= max_age
    fin003_checked = f"{age} days old (limit {max_age})"
    checks.append({"rule_id": "FIN-003", "name": "30-day filing deadline",
                   "checked": fin003_checked, "passed": fin003_passed})
    if not fin003_passed and decision == "_pending":
        decision, decided_by = "refused", "FIN-003"

    # Step 5 — FIN-008: duplicate check
    key = (_norm(claim["vendor"]), expense_date)
    fin008_passed = key not in seen
    fin008_checked = f"vendor '{claim['vendor'].strip()}' on {expense_date}"
    checks.append({"rule_id": "FIN-008", "name": "No duplicate claim",
                   "checked": fin008_checked, "passed": fin008_passed})
    if not fin008_passed:
        decision, decided_by = "refused", "FIN-008"  # overrides FIN-003

    # Step 6 — if all rules passed, approve
    if decision == "_pending":
        decision, decided_by = "approved", "AUTO-001"

    # Step 7 — return
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
