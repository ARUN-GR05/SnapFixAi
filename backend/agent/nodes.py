import asyncio
from functools import lru_cache
import json
import re
from agent import prompts
from agent.state import AgentState
from config import config
from mcp_server.client import call_tool
from services import ml_service, rag_service, vision_service, voice_service
from services.llm_client import chat_model


def _trace(state: AgentState, step: str) -> list[str]:
    return state.get("trace", []) + [step]


def input_parser(state: AgentState):
    text = state.get("text", "")
    if "audio" in state:
        text = f"{text} {voice_service.transcribe(*state['audio'])}".strip()
    seen = vision_service.analyze_image(*state["image"]) if "image" in state else vision_service.VisionResult()
    code = re.search(r"\bE\d{2}\b", text, re.I)
    serial = re.search(r"\bWM-\d{4}\b", text, re.I)
    error_code = (seen.error_code or (code.group() if code else "")).strip().upper() or None
    serial_no = (seen.serial_no or (serial.group() if serial else "")).strip().upper() or None
    query = " ".join(filter(None, [text.strip(), error_code, seen.visible_damage]))
    return {"query": query, "error_code": error_code,
            "serial_no": serial_no,
            "retries": 0, "trace": _trace(state, "input")}


def ml_triage(state: AgentState):
    query = state["query"].strip()
    urgency = ml_service.predict_urgency(query) if query else "Low"
    return {"urgency": urgency, "trace": _trace(state, f"triage: {urgency}")}


def rag_retrieve(state: AgentState):
    docs = rag_service.retrieve(state["query"]) if state["query"].strip() else []
    return {"docs": docs, "trace": _trace(state, f"manual search: {len(docs)} chunks")}


async def grade_documents(state: AgentState):
    """Filter retrieved excerpts via exact code match or a single batched LLM call."""
    docs = state["docs"]
    if not docs:
        return {"docs": [], "relevant": False, "trace": _trace(state, "graded: 0 relevant")}

    code = state.get("error_code")
    if code:
        code_re = re.compile(rf"\b{re.escape(code)}\b", re.I)
        matched = [d for d in docs if code_re.search(d["text"])]
        if matched:
            return {"docs": matched, "relevant": True,
                    "trace": _trace(state, f"graded: {len(matched)} relevant")}

    numbered = "\n\n".join(f"[{i}] {d['text'][:500]}" for i, d in enumerate(docs, 1))
    reply = await chat_model(max_tokens=24).ainvoke(
        prompts.GRADE_BATCH.format(q=state["query"], docs=numbered)
    )
    picks = {int(n) for n in re.findall(r"\b\d+\b", reply.content)}
    relevant = [d for i, d in enumerate(docs, 1) if i in picks]
    return {"docs": relevant, "relevant": bool(relevant),
            "trace": _trace(state, f"graded: {len(relevant)} relevant")}


def rewrite_query(state: AgentState):
    query = chat_model(max_tokens=40).invoke(prompts.REWRITE.format(q=state["query"])).content
    return {"query": query, "retries": state["retries"] + 1, "trace": _trace(state, "query rewritten")}


async def mcp_tools(state: AgentState):
    """Run warranty and part price lookups concurrently."""
    tasks = {}
    if state.get("serial_no"):
        tasks["warranty"] = call_tool("check_warranty", {"serial_no": state["serial_no"]})
    if state.get("error_code"):
        tasks["part"] = call_tool("lookup_part_price", {"error_code": state["error_code"]})
    if not tasks:
        return {"tools": {}, "trace": _trace(state, "tools: none")}
    keys = list(tasks)
    values = await asyncio.gather(*(tasks[k] for k in keys))
    results = dict(zip(keys, values))
    return {"tools": results, "trace": _trace(state, f"tools: {', '.join(results)}")}


@lru_cache(maxsize=64)
def _cached_synthesize(
    base_url: str,
    api_key: str,
    model_name: str,
    query: str,
    urgency: str,
    tools_json: str,
    docs_text: str,
) -> str:
    del base_url, api_key, model_name
    return chat_model(max_tokens=260).invoke(
        prompts.SYNTHESIZE.format(q=query, urgency=urgency, tools=tools_json, docs=docs_text)
    ).content


def synthesize(state: AgentState):
    if config.llm_enabled:
        docs = "\n".join(f"[{d['source']} p.{d['page']}] {d['text'][:750]}" for d in state["docs"][:3]) or "none"
        tools_json = json.dumps(state["tools"], sort_keys=True)
        answer = _cached_synthesize(
            config.OPENAI_BASE_URL,
            config.OPENAI_API_KEY,
            config.CHAT_MODEL,
            state["query"],
            state["urgency"],
            tools_json,
            docs,
        )
    else:
        answer = f"Demo mode (no API key). Urgency: {state['urgency']}. Tool results: {state['tools']}"
        if state["urgency"] == "Critical":
            answer = "Switch off power and water and do not use the machine. " + answer
    return {"answer": answer, "trace": _trace(state, "answer")}
