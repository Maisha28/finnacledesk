# Module 5 — Requirement verification questions

Answer by filling in the `[Answer]:` line under each question.
My recommended option is marked ★.

---

## Q1 — Token expiry boundary

The docstring says `check_token` returns "expired" when `now` is **at or after** the expiry.
The test confirms this (`NOW - 1` → expired, `NOW` → expired).
I will implement it exactly as written: `now >= expires_at` means expired.

★ A. Yes, treat the boundary as expired (now >= expiry → expired).
   B. Treat the boundary as still valid (now > expiry → expired).
   C. Other (please describe).

[Answer]:A

---

## Q2 — Claim ID format validation in `check_token`

The docstring says claim IDs "look like EXP-0035" (letters, hyphen, digits).
`approvals.py` uses the pattern `EXP-\d+`.
I will accept any string matching `EXP-\d+` and reject anything else as "invalid".

★ A. Only `EXP-\d+` is a valid claim ID in a token.
   B. Accept any non-empty string as the claim ID part (leave format checking to the caller).
   C. Other (please describe).

[Answer]:A

---

## Q3 — Whitespace in a token

If the token passed to `check_token` has leading or trailing spaces, `approvals.py` already strips it (`(token or "").strip()`), so my function will receive a clean string.
I do not need to strip again inside `links.py`.

★ A. Correct — `approvals.py` strips; `links.py` does not need to.
   B. Strip inside `check_token` anyway, for safety.
   C. Other (please describe).

[Answer]:A

---

## Q4 — `record_decision` return type

The tests assert `record_decision(...)  is True` and `is False` — the strict identity check, not just truthiness.
I will return the Python literals `True` and `False`, not `1` and `0`.

★ A. Return `True` / `False` (the Boolean literals).
   B. The row count (`1` or `0`) is fine; the tests use `==` not `is`.

   *(Note: the tests actually use `is True` and `is False`, so option B would fail. I am confirming A is required.)*

[Answer]:A

---

## Assumptions I am making (no question needed)

1. **`hmac` and `hashlib` only** — I will use `import hmac` and `import hashlib` and nothing else for the signature, as the rules require.
2. **`decided_by` column** — The test for `record_decision` checks `decided_by = 'manager'` after the update, so my UPDATE must set both `status` and `decided_by` in one statement.
3. **No commit in `record_decision`** — `approvals.py` runs the function inside `BEGIN IMMEDIATE … COMMIT/ROLLBACK`, so I must not call `conn.commit()`.
4. **Signature encoding** — `payload` is encoded as UTF-8 bytes before signing, and the result is the hex digest (lowercase), 64 characters for SHA-256.
