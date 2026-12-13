"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time  # B1
from typing import TypedDict

from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import (  # B1
    ai_step,
    call_model,
    call_tool,
    list_tools,
    tool_reply,
    tool_step,
)

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# B2 — the state dict that flows through every node of the graph
class AgentState(TypedDict):
    contents: list        # the conversation so far (list of genai Content objects)
    tools: list           # tool schemas returned by list_tools()
    steps: list           # "What I did" entries shown in the chat page
    tool_results: list    # raw tool data, used by handler.py for citations
    ai_calls: int         # how many times we have called call_model() so far
    input_tokens: int
    output_tokens: int
    total_tokens: int
    reply: str            # the model's most recent text reply
    asker_id: str         # forwarded to call_tool() so it knows who is asking
    session: object       # the MCP ClientSession (passed through, not changed)


# B3 — model step: one AI call, update conversation and counters
async def _model_step(state: AgentState) -> dict:
    result = await call_model(state["contents"], state["tools"])

    new_contents = list(state["contents"])
    new_contents.append(result["content"])

    new_steps = list(state["steps"])
    new_steps.append(ai_step(state["ai_calls"] + 1, result))

    usage = result["usage_metadata"]
    return {
        "contents": new_contents,
        "steps": new_steps,
        "reply": result["text"],
        "ai_calls": state["ai_calls"] + 1,
        "input_tokens": state["input_tokens"] + usage["input_tokens"],
        "output_tokens": state["output_tokens"] + usage["output_tokens"],
        "total_tokens": state["total_tokens"] + usage["total_tokens"],
    }


# B4 — tool step: call every tool the model requested, then append the results
async def _tool_step(state: AgentState) -> dict:
    # Pull the function calls out of the last content the model produced
    tool_calls = [p.function_call for p in state["contents"][-1].parts if p.function_call]

    pairs = []
    new_steps = list(state["steps"])
    new_tool_results = list(state["tool_results"])

    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as exc:
            result = exc
        elapsed = round(time.time() - start, 2)

        pairs.append((call, result))
        new_steps.append(tool_step(call.name, result, elapsed))
        new_tool_results.append({"name": call.name, "data": result if not isinstance(result, Exception) else None})

    new_contents = list(state["contents"])
    new_contents.append(tool_reply(pairs))

    return {
        "contents": new_contents,
        "steps": new_steps,
        "tool_results": new_tool_results,
    }


# B5 — routing edge: read state, return the next node name or END — no state changes here
def _route(state: AgentState) -> str:
    tool_calls = [p.function_call for p in state["contents"][-1].parts if p.function_call]
    if tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    return END


# B6 — build and compile the graph once at import time
_builder = StateGraph(AgentState)
_builder.add_node("model_step", _model_step)
_builder.add_node("tool_step", _tool_step)
_builder.set_entry_point("model_step")
_builder.add_conditional_edges("model_step", _route)
_builder.add_edge("tool_step", "model_step")
_graph = _builder.compile()


# B7 — public entry point called by handler.py via mcp_runtime.run_with_mcp
async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    from google.genai import types  # local import to avoid circular issues at module level

    tools = await list_tools(session)

    initial_state: AgentState = {
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "steps": [],
        "tool_results": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "asker_id": asker_id,
        "session": session,
    }

    final = await _graph.ainvoke(initial_state)

    return {
        "reply": final["reply"],
        "steps": final["steps"],
        "ai_calls": final["ai_calls"],
        "input_tokens": final["input_tokens"],
        "output_tokens": final["output_tokens"],
        "total_tokens": final["total_tokens"],
        "tool_results": final["tool_results"],
    }
