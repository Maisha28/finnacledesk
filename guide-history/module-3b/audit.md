# Audit Trail — Module 3b

## Start, 2026-12-13T07:16:27Z
**Student said:**
```
## Included Rules

  [System-injected rules — apply these constraints to your work, but continue answering the user's request. Do not acknowledge or summarize these rules in your response.]
  Workspace-level rules take precedence over global-level rules when conflicts exist.

### core-workflow-cr [Workspace]

<user-rule id=core-workflow-cr>
(G.U.I.D.E. classroom workflow rules)
</user-rule>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read all given files. Created guide-docs/ structure and guide-state.md. Writing requirements questions.
**Decision:** Proceeding to Requirements stage.

## Requirements questions answered, 2026-12-13T07:18:46Z
**Student said:** "i answered" / "i filled"
**Done:** Read answers: Q1 = B ("Access refused" / "You can only ask about your own expense claims."), Q2 = A (empty string, let handler.py supply the fallback). Both fit together with no conflicts. Wrote requirements.md.
**Decision:** Proceeding to requirements approval.

## Requirements approved, 2026-12-13T07:20:14Z
**Student said:** "approved"
**Done:** Requirements approved. Writing execution plan.
**Decision:** requirements.md is final. Moving to Execution plan stage.

## Execution plan approved, 2026-12-13T07:21:43Z
**Student said:** "approved"
**Done:** Execution plan approved. Writing code generation plan.
**Decision:** execution-plan.md is final. Moving to Code generation plan stage.

## Code generation plan approved, 2026-12-13T07:23:02Z
**Student said:** "approved"
**Done:** Code generation plan approved. Writing code now.
**Decision:** code-generation-plan.md is final. Moving to Code and test run stage.

## Finish, 2026-12-13T07:36:17Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3b: the guard and the agent\"."
**Done:** Updated guide-state.md to Finish stage. Running git add, key check, and commit.
**Decision:** Module 3b complete pending commit.
