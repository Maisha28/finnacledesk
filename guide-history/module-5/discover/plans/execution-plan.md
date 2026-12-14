# Module 5 — Execution plan

## Files changed
| File | Change |
|---|---|
| `links.py` | Fill in the four functions (the only file that changes) |

## Files not changed
`approvals.py`, `approval_pages.py`, `tests/test_module5.py`, and every other file in the project.

---

## Work, in order

### Unit 1 — `sign(payload, key)`
Add `import hmac` and `import hashlib` at the top of `links.py`.
Implement `sign` using `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`.
This produces 64 lowercase hex characters, which is what the test checks against a known value.

### Unit 2 — `make_token(claim_id, decision, expires_at, key)`
Join the three parts into a payload string: `f"{claim_id}.{decision}.{expires_at}"`.
Append a dot and the result of `sign(payload, key)`.
Return the full string.

### Unit 3 — `check_token(token, key, now)`
Split the token on `.` into exactly four parts. If not four parts, return `("invalid", "", "")`.
Validate each part against its pattern using `re.fullmatch`:
- claim_id: `EXP-\d+`
- decision: `approve|reject`
- expiry: `\d{1,12}`
- signature: `[0-9a-f]{64}`

If any part fails, return `("invalid", "", "")`.

Re-compute the expected signature over the first three parts joined by dots, using `sign()`.
Compare with `hmac.compare_digest(expected, provided)`. If they differ, return `("invalid", "", "")`.

Check expiry: if `now >= int(expiry_part)`, return `("expired", claim_id, decision)`.

Otherwise return `("ok", claim_id, decision)`.

**Why this order matters:** form check first (cheap), then signature check (cryptographic), then expiry. Expiry comes last because a token with a bad signature should be "invalid" even if it looks expired — an attacker shouldn't learn anything from which error fires.

### Unit 4 — `record_decision(conn, claim_id, new_status)`
Execute one UPDATE:
```sql
UPDATE claims
SET status = ?, decided_by = 'manager'
WHERE claim_id = ? AND status = 'manager_review'
```
Check `cursor.rowcount`. Return `True` if `rowcount == 1`, `False` if `rowcount == 0`.
Do not call `conn.commit()`.

---

## Tests to run
1. `uv run pytest tests/test_module5.py` — the nine locked tests.
2. `uv run pytest` — all tests from earlier modules must still pass.
3. `uv run approvals.py list` — shows RC-10 waiting with Approve and Reject links.
4. `uv run approvals.py decide "<approve link>"` — prints "Decision recorded: approved".
5. Same command again — prints "Decision already recorded".
6. `uv run check.py` — every line PASS.

## What I will not build
- No changes to the web pages, the database schema, or any other module's code.
- No extra tests (the locked tests cover all requirements completely).
