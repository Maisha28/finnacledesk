# Module 5 — Requirements

## Goal
Fill in the four functions in `links.py` so that the manager's Approve and Reject links cannot be forged, and so that only the first click on a link is recorded — no matter how many times the link is used.

---

## Functional requirements

### FR-1 Signing (sign)
`sign(payload, key)` returns the HMAC-SHA256 of `payload` encoded as UTF-8, using `key`, expressed as 64 lowercase hexadecimal characters.
**Test:** `sign("EXP-0035.approve.1800172800", b"k"*32)` must equal `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`.

### FR-2 Token creation (make_token)
`make_token(claim_id, decision, expires_at, key)` returns a string of the form `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots.
**Test:** A token for `("EXP-0035", "approve", LATER, KEY)` starts with `"EXP-0035.approve."` and contains exactly three dots.

### FR-3 Token validation (check_token)
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is one of three values:
- `"invalid"` — the token does not match the expected form (`EXP-\d+`, decision is `approve` or `reject`, expiry is digits, signature is 64 hex characters), or the signature does not match.
- `"expired"` — the form and signature are valid, but `now >= expires_at`.
- `"ok"` — the form, signature and expiry are all good.

For `"invalid"`, `claim_id` and `decision` are returned as empty strings. Signatures are compared with `hmac.compare_digest`, never `==`.
**Tests:** A changed character in any part → invalid; wrong key → invalid; bad form → invalid; `now >= expires_at` → expired; valid token with `now < expires_at` → ok.

### FR-4 Recording a decision (record_decision)
`record_decision(conn, claim_id, new_status)` updates the claim's `status` to `new_status` and `decided_by` to `"manager"`, but only if `status` is currently `"manager_review"`. It uses one `UPDATE … WHERE claim_id = ? AND status = 'manager_review'` and returns `True` if that UPDATE changed one row (this click was first), or `False` if it changed zero rows (already decided). It does not commit.
**Tests:** First call → `True`, row updated; second call → `False`, row unchanged; claim not in `manager_review` → `False`.

---

## Guardrails (what must never happen, and how code enforces it)

| What must never happen | How code enforces it |
|---|---|
| A forged or altered link is accepted | `hmac.compare_digest` checks every bit of the signature; any change → `"invalid"` |
| A link signed with a different key is accepted | The signature check catches it; the key never leaves `approvals.py` |
| A second click changes the decision | One `UPDATE … WHERE status = 'manager_review'`; zero rows changed means no effect |
| Two simultaneous clicks both succeed | `approvals.py` uses `BEGIN IMMEDIATE`, which locks the database; only one transaction proceeds |
| The key appears in code or logs | `links.py` never prints, logs or stores the key; it only uses it inside `hmac.new()` |

---

## Scope

Change only `links.py`. The given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`) are not touched.
