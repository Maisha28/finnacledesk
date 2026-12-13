# Execution plan — Module 3b: the guard and the agent

## Files that change

| File | What changes |
|---|---|
| `guard.py` | Fill `refusal_for(text, asker_id)` — the only function in the file |
| `agent.py` | Fill `answer(session, text, asker_id)` — the only function in the file |

No other application file changes. `handler.py`, `model_tools.py`, `mcp_runtime.py`,
`main.py`, and all test files stay exactly as they are.

---

## Work, in order

### Unit 1 — `guard.py`

1. Import `re`.
2. Compile a pattern that matches a staff ID: letter `E` or `e`, followed by exactly
   three digits (`\b[Ee]\d{3}\b`).
3. Find all matches in the message text (case-insensitive scan).
4. Normalise each match to upper case and compare it to `asker_id.upper()`.
5. If any match is a different employee's ID, return `{"title": "Access refused",
   "reason": "You can only ask about your own expense claims."}`.
6. Otherwise return `None`.

This is pure Python — no async, no imports from the project.

### Unit 2 — `agent.py`

1. Import `langgraph` (`StateGraph`, `END`), `typing` (`TypedDict`, `Literal`), and
   the helpers from `model_tools` (`list_tools`, `call_model`, `call_tool`,
   `tool_reply`, `ai_step`, `tool_step`).
2. Define a `TypedDict` for the graph state with fields:
   - `contents` — the conversation list (`list`)
   - `tools` — the tool schemas (`list`)
   - `steps` — "What I did" entries (`list`)
   - `tool_results` — raw tool data for citations (`list`)
   - `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens` — integers
   - `reply` — the final text (`str`)
   - `asker_id` — passed through so the tool step can read it (`str`)
3. Write the **model step** (async function):
   - Calls `call_model(state["contents"], state["tools"])`.
   - Appends the model's `content` object to `contents`.
   - Appends an `ai_step` to `steps`.
   - Accumulates token counts; increments `ai_calls`.
   - Saves `reply` from the result's `text` field.
   - Returns the updated state fields.
4. Write the **tool step** (async function):
   - Iterates over the tool calls in the last model reply (`contents[-1].parts`).
   - For each tool call, calls `call_tool(session, name, args, asker_id)` (with
     timing), appends a `tool_step`, and collects `(call, result)` pairs.
   - Builds the tool reply message with `tool_reply(pairs)` and appends it to
     `contents`.
   - Appends each tool result to `tool_results`.
   - Returns the updated state fields.
5. Write the **routing edge** (plain function, no `async`, no state changes):
   - Reads `ai_calls` and the last content's tool calls from state.
   - Returns `"tool_step"` if there are pending tool calls and `ai_calls <
     MAX_AI_CALLS`.
   - Returns `END` otherwise.
6. Build the graph: add both nodes, set the entry point to `model_step`, add the
   conditional edge after `model_step`, add an unconditional edge from `tool_step`
   back to `model_step`, and compile.
7. In `answer()`, load tools with `list_tools(session)`, build the initial state, run
   `await graph.ainvoke(state)`, and return the result dict.

---

## Tests that must pass

All tests in `tests/test_module3b.py` (locked file, not changed):
- `test_the_guard_refuses_another_employees_id` (3 parametrised cases)
- `test_the_guard_lets_through_no_id_or_the_askers_own` (3 parametrised cases)
- `test_a_refused_message_makes_no_ai_call_and_no_tool_call`
- `test_the_agent_calls_the_tool_then_answers`
- `test_the_steps_are_in_the_order_they_happened`
- `test_the_tokens_are_added_up`
- `test_the_agent_stops_after_four_ai_calls`
- `test_two_messages_in_a_row_through_the_chat_page`

---

## What we will not do

- No conversation memory (history between messages).
- No questions back to the user.
- No YAML allow-list for permitted queries.
- No changes to `handler.py`, `model_tools.py`, `mcp_runtime.py`, or any test file.
