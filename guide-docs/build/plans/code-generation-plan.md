# Module 5 — Code generation plan

One file changes: `links.py`. Steps are in dependency order.

---

- [x] **Step 1 — Add imports**
  Add `import hashlib` and `import re` at the top of `links.py` (alongside the `import hmac` that is already needed).
  `sqlite3` is already imported. No other imports are needed.

- [x] **Step 2 — Implement `sign(payload, key)`**
  Body: `return hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`
  This is a one-liner. The result is always 64 lowercase hex characters.
  Verify mentally: `hmac.new` takes `(key, msg, digestmod)`; `.hexdigest()` returns lowercase hex.

- [x] **Step 3 — Implement `make_token(claim_id, decision, expires_at, key)`**
  Build the payload: `payload = f"{claim_id}.{decision}.{expires_at}"`
  Return: `f"{payload}.{sign(payload, key)}"`
  This appends the 64-character signature as the fourth dot-separated field.

- [x] **Step 4 — Implement `check_token(token, key, now)`**
  4a. Split on `"."` into exactly four parts; if not four, return `("invalid", "", "")`.
  4b. Validate each part with `re.fullmatch`:
      - part 0 (claim_id): `r"EXP-\d+"`
      - part 1 (decision): `r"approve|reject"`
      - part 2 (expiry):   `r"\d{1,12}"`
      - part 3 (signature): `r"[0-9a-f]{64}"`
      If any fails, return `("invalid", "", "")`.
  4c. Re-compute the expected signature: `sign(f"{parts[0]}.{parts[1]}.{parts[2]}", key)`
  4d. Compare with `hmac.compare_digest(expected, parts[3])`. If False, return `("invalid", "", "")`.
  4e. Check expiry: if `now >= int(parts[2])`, return `("expired", parts[0], parts[1])`.
  4f. Return `("ok", parts[0], parts[1])`.

- [x] **Step 5 — Implement `record_decision(conn, claim_id, new_status)`**
  Execute:
  ```sql
  UPDATE claims SET status = ?, decided_by = 'manager'
  WHERE claim_id = ? AND status = 'manager_review'
  ```
  with parameters `(new_status, claim_id)`.
  Return `cursor.rowcount == 1` (Python evaluates this as `True` or `False`).
  Do not call `conn.commit()`.

- [x] **Step 6 — Run `uv run pytest tests/test_module5.py`**
  All nine tests must pass. Quote the summary line.
  **Output:** `9 passed in 0.13s`

- [x] **Step 7 — Run `uv run pytest`**
  Every test from earlier modules must still pass. Quote the summary line.
  **Output:** `59 passed in 84.83s (0:01:24)`

- [x] **Step 8 — Run `uv run approvals.py list` and `uv run approvals.py decide`**
  Show the waiting claim, run the Approve link, run it again. Quote all output.
  **list output:** `1 claim(s) waiting for the manager: EXP-0035  Sneha Patil (E013) …`
  **first decide:** `Decision recorded: approved`
  **second decide:** `Decision already recorded: approved. Nothing was changed.`

- [x] **Step 9 — Run `uv run check.py`**
  **Output:** `Results: 8/9 checks passed` — the one failure is `POST /api/chat response missing 'usage'`,
  caused by an SSL certificate error on this machine when connecting to generativelanguage.googleapis.com.
  This is a network/environment issue, not caused by anything in `links.py`. All other checks PASS,
  including `PASS: data/approval.key is listed in .gitignore`.
