# Requirements verification questions — Module 3b

Answer by filling in the `[Answer]:` line under each question.
My recommended option is marked ★.

---

## Q1 — What should the guard's refusal message say?

The guard needs a title (shown as the step heading) and a reason (shown as the detail).
Which wording fits best?

A. Title: "Access denied" / Reason: "You can only view your own claims."
B. ★ Title: "Access refused" / Reason: "You can only ask about your own expense claims." 
C. Title: "Not allowed" / Reason: "Staff ID in question does not match your identity."
D. Other (please describe)

**Why B:** It uses plain language the employee will understand, matches the finance help-desk
tone, and is specific about what was refused.

[Answer]: B

---

## Q2 — What happens when the model hits the 4-call limit without giving a text answer?

If the model keeps asking for tools and we stop it at 4 calls, the reply field will be empty.
What should the agent return as the reply in that case?

A. ★ An empty string `""` (the caller, `handler.py`, already has a fallback message for this).
B. A fixed apology string like "I was unable to answer after the maximum number of steps."
C. Raise an exception so the caller knows the agent stopped early.
D. Other (please describe)

**Why A:** `handler.py` already substitutes `"I couldn't answer that here. Please contact the
Finance team."` when `reply` is empty, so the agent doesn't need to duplicate that logic.
The test `test_the_agent_stops_after_four_ai_calls` does not check the reply text, only that
`model.calls <= 4`.

[Answer]: A

---

## Assumptions I am making

These are things the module prompt implies but does not state explicitly.
If any of these are wrong, tell me and I will adjust the requirements.

1. **Staff ID pattern**: the guard matches `E` (or `e`) followed by exactly three digits, for
   example `E012` or `e017`. The test cases use this pattern. If your project uses a different
   format (like `EMP-012`), let me know.

2. **Case-insensitive match**: `e012` and `E012` are the same ID. The tests confirm this.

3. **LangGraph state dict fields**: the state carries `contents` (the conversation so far),
   `tools`, `steps`, `tool_results`, and the four usage counters. All changes happen inside
   the two step functions, never inside the routing edge.

4. **`call_model` import**: `agent.py` will import `call_model` directly from `model_tools`
   (`from model_tools import call_model`). The test patches both `model_tools.call_model` and
   `agent.call_model`, so this is safe.

5. **No conversation memory**: this module does not persist history between messages. Each
   call to `answer()` starts fresh with just the employee's one message.
