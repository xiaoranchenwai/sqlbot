from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from .state import State
from .nodes import (
    report_node,
    execute_node,
    create_planner_node,
    update_planner_node,
    data_header_analysis_node,
    is_template_node
)


def _build_base_graph():
    """Build and return the base state graph with all nodes and edges."""
    builder = StateGraph(State)
    builder.add_edge(START, "is_template_node")
    builder.add_node("is_template_node", is_template_node)
    builder.add_node("data_header_analysis_node", data_header_analysis_node)
    builder.add_node("create_planner", create_planner_node)
    builder.add_node("update_planner", update_planner_node)
    builder.add_node("execute", execute_node)
    builder.add_node("report", report_node)
    builder.add_edge("report", END)
    return builder


def build_graph_with_memory():
    """Build and return the agent workflow graph with memory."""
    memory = MemorySaver()
    builder = _build_base_graph()
    return builder.compile(checkpointer=memory)


def build_graph():
    """Build and return the agent workflow graph without memory."""
    # build state graph
    builder = _build_base_graph()
    return builder.compile()


graph = build_graph()


inputs = {"user_message": 'user_message', 
            "plan": None,
            "observations": [], 
            "final_report": "",
            "workspace": "工作路径",
            "template": ""}


outputs = graph.stream(inputs, {"recursion_limit":100}, stream_mode='updates')
print(outputs)