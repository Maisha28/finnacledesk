# Code generation plan — Module 3b: the guard and the agent

Each step has a checkbox. I will tick it in the same turn as I write the code for it.

---

## Part A — `guard.py`

- [ ] **A1** Import `re` at the top of the file.
- [ ] **A2** Define the staff-ID regex pattern as a module-level constant:
  `_STAFF_ID = re.compile(r"\b[Ee]\d{3}\b")`.
  *Why a constant:* compiling once is faster; it also makes the pattern easy to read
  and test in isolation.
- [ ] **A3** In `refusal_for`, find all matches with `_STAFF_ID.findall(text)`.
- [ ] **A4** Normalise every match to upper case. Compare each to `asker_id.upper()`.
  If any match differs, return `{"title": "Access refused", "reason": "You can only
  ask about your own expense claims."}`.
- [ ] **A5** If no match differs (or there are no matches), return `None`.

---

## Part B — `agent.py`

- [ ] **B1** Add imports:
  - `asyncio`, `time` from the standard library
  - `TypedDict`, `Literal` from `typing`
  - `langgraph.graph`: `StateGraph`, `END`
  - from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`,
    `ai_step`, `tool_step`
  - `types` from `google.genai` (already used by `tool_reply`)

- [ ] **B2** Define `AgentState(TypedDict)` with these fields:
  ```
  contents: list        # the conversation so far
  tools: list           # tool schemas from list_tools()
  steps: list           # "What I did" entries
  tool_results: list    # raw tool data, used by handler.py for citations
  ai_calls: int
  input_tokens: int
  output_tokens: int
  total_tokens: int
  reply: str
  asker_id: str         # passed through so the tool step can forward it
  session: object       # the MCP ClientSession
  ```

- [ ] **B3** Write `async def _model_step(state: AgentState) -> dict`:
  - Call `await call_model(state["contents"], state["tools"])` and store the result.
  - Append `result["content"]` to a copy of `contents`.
  - Append `ai_step(state["ai_calls"] + 1, result)` to `steps`.
  - Return updated fields: `contents`, `steps`, `reply` (from `result["text"]`),
    `ai_calls` incremented by 1, and the three token counters accumulated.

- [ ] **B4** Write `async def _tool_step(state: AgentState) -> dict`:
  - Pull the tool calls from the last content: `state["contents"][-1].parts`, filter
    for `p.function_call`.
  - For each tool call, record `start = time.time()`, call
    `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`,
    compute elapsed, and collect `(call, result_or_exception)` pairs.
  - Append a `tool_step(call.name, result, elapsed)` to `steps` for each call.
  - Append `{"name": call.name, "data": result}` to `tool_results` for each call.
  - Build the tool reply message: `tool_reply(pairs)` and append it to `contents`.
  - Return updated `contents`, `steps`, `tool_results`.

- [ ] **B5** Write `def _route(state: AgentState) -> str`:
  - Read the tool calls from the last content (same filter as B4).
  - If there are tool calls **and** `state["ai_calls"] < MAX_AI_CALLS`, return
    `"tool_step"`.
  - Otherwise return `END`.
  - **No state changes here** — only reads and a return value.

- [ ] **B6** Build and compile the graph:
  ```python
  _builder = StateGraph(AgentState)
  _builder.add_node("model_step", _model_step)
  _builder.add_node("tool_step", _tool_step)
  _builder.set_entry_point("model_step")
  _builder.add_conditional_edges("model_step", _route)
  _builder.add_edge("tool_step", "model_step")
  _graph = _builder.compile()
  ```

- [ ] **B7** Write `async def answer(session, text, asker_id) -> dict`:
  - Load tools: `tools = await list_tools(session)`.
  - Build the initial state: `contents` = one user message, all counters = 0,
    `steps` = `[]`, `tool_results` = `[]`, `reply` = `""`, `session` = session,
    `asker_id` = asker_id.
  - Run: `final = await _graph.ainvoke(initial_state)`.
  - Return:
    ```python
    {
        "reply": final["reply"],
        "steps": final["steps"],
        "ai_calls": final["ai_calls"],
        "input_tokens": final["input_tokens"],
        "output_tokens": final["output_tokens"],
        "total_tokens": final["total_tokens"],
        "tool_results": final["tool_results"],
    }
    ```

---

## Checklist against `checklists/module-3b.md` — Code generation plan section

- The agent is a LangGraph `StateGraph` with a model step, a tool step and a routing
  edge. ✓ (steps B3–B6)
- State changes only inside the steps (nodes); the edge only chooses where to go
  next. ✓ (B5 says "No state changes here")
- The model is called only through the given `call_model()`, and tools only through
  the given `call_tool()`. ✓ (B3 and B4)
- `langgraph` stays at 1.2.16, as pinned. ✓ (no version change, just an import)
