# Requirements — Module 3b: the guard and the agent

## Goal

Give FinnacleDesk an agentic answer loop: the AI model decides which tool to call,
the desk calls it, and the model answers from what the tool returned. Two hard
guardrails are enforced in code — not in a prompt — because code cannot be talked
out of a rule.

---

## Functional requirements

### FR-1 — The guard refuses cross-employee queries before any AI call

If a message contains a staff ID (pattern: `E` or `e` followed by exactly three
digits, e.g. `E012`, `e017`) that is **not** the asker's own ID, `guard.refusal_for`
returns a dict with:

- `title`: `"Access refused"`
- `reason`: `"You can only ask about your own expense claims."`

If the message contains no staff ID, or only the asker's own ID, it returns `None`
and the message proceeds normally.

**How it is enforced in code:** `handler.py` calls `guard.refusal_for` before
calling `agent.answer` or the AI model. The refusal is structural — no AI call is
possible if the guard fires.

**Test:** `test_the_guard_refuses_another_employees_id` (parametrised),
`test_the_guard_lets_through_no_id_or_the_askers_own` (parametrised),
`test_a_refused_message_makes_no_ai_call_and_no_tool_call`.

---

### FR-2 — The agent loop: model → tool → model → answer

`agent.answer` runs a LangGraph `StateGraph` with two nodes:

- **model step**: calls `call_model(contents, tools)`, appends the model's reply to
  the conversation, records an `ai_step`, and accumulates token counts.
- **tool step**: for each tool call the model requested, calls `call_tool`, appends
  the results to the conversation with `tool_reply`, and records a `tool_step` and a
  `tool_results` entry.

A routing edge after the model step goes to the tool step if the model asked for
tools **and** fewer than `MAX_AI_CALLS` (4) AI calls have been made; otherwise it
ends the graph.

After the tool step, the graph goes back to the model step unconditionally.

**Test:** `test_the_agent_calls_the_tool_then_answers`,
`test_the_steps_are_in_the_order_they_happened`.

---

### FR-3 — Steps are returned in the order they happened

The `steps` list in the returned dict contains one entry per AI call (`ai_step`) and
one entry per tool call (`tool_step`), in the exact order they occurred. For one tool
call: `[ai, tool, ai]`.

**Test:** `test_the_steps_are_in_the_order_they_happened`.

---

### FR-4 — Token counts are summed across all AI calls

The returned dict includes `ai_calls`, `input_tokens`, `output_tokens`, and
`total_tokens`, each summed over every `call_model` call in the loop.

**Test:** `test_the_tokens_are_added_up`.

---

### FR-5 — The agent stops after at most 4 AI calls

`MAX_AI_CALLS = 4` is a module-level constant in `agent.py`. The routing edge checks
this count and ends the graph instead of calling the model a fifth time. If no text
reply has been produced, `reply` is `""` (the caller handles the fallback message).

**How it is enforced in code:** the routing edge reads `ai_calls` from state and
returns `END` when the count reaches `MAX_AI_CALLS`, regardless of what the model
wants to do next.

**Test:** `test_the_agent_stops_after_four_ai_calls`.

---

### FR-6 — The agent works across two consecutive chat-page requests

Each call to `agent.answer` starts fresh: its own conversation list, zeroed counters,
and a fresh MCP session (provided by `mcp_runtime.run_with_mcp`). No state leaks
between messages.

**Test:** `test_two_messages_in_a_row_through_the_chat_page`.

---

## Guardrails (what must never happen)

| What must never happen | How code prevents it |
|---|---|
| A message about another employee's claims reaches the AI model | `guard.refusal_for` returns a refusal dict; `handler.py` returns early before calling `agent.answer` |
| The model loops indefinitely and spends money | The routing edge enforces `MAX_AI_CALLS = 4`; the graph ends at that limit |
| State is changed inside a routing edge | All mutations are inside the two step functions; edges only return a node name or `END` |

---

## What is not in scope

Conversation memory, questions back to the user, and a YAML allow-list are part of
the full build shown by the facilitator and are not built here.
