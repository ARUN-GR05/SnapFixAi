from langgraph.graph import END, START, StateGraph
from agent import nodes
from agent.state import AgentState


def after_grading(state: AgentState) -> str:
    # One rewrite at most
    if state["relevant"] or state["retries"] >= 1:
        return "mcp_tools"
    return "rewrite_query"


def after_retrieve(state: AgentState) -> str:
    return "grade_documents" if state["docs"] else "mcp_tools"


g = StateGraph(AgentState)
for name in ["input_parser", "ml_triage", "rag_retrieve", "grade_documents", "rewrite_query", "mcp_tools", "synthesize"]:
    g.add_node(name, getattr(nodes, name))
g.add_edge(START, "input_parser")
g.add_edge("input_parser", "ml_triage")
g.add_edge("ml_triage", "rag_retrieve")
g.add_conditional_edges("rag_retrieve", after_retrieve, ["grade_documents", "mcp_tools"])
g.add_conditional_edges("grade_documents", after_grading, ["rewrite_query", "mcp_tools"])
g.add_edge("rewrite_query", "rag_retrieve")
g.add_edge("mcp_tools", "synthesize")
g.add_edge("synthesize", END)
graph = g.compile()
