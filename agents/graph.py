from langgraph.graph import StateGraph, END
from agents.state import AgentState
from agents.nodes.planner import planner_node
from agents.nodes.retrieval import retrieval_node
from agents.nodes.event_understanding import event_understanding_node
from agents.nodes.risk_assessment import risk_assessment_node
from agents.nodes.recommendation import recommendation_node

def create_scria_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("planner", planner_node)
    workflow.add_node("retrieval", retrieval_node)
    workflow.add_node("event_understanding", event_understanding_node)
    workflow.add_node("risk_assessment", risk_assessment_node)
    workflow.add_node("recommendation", recommendation_node)
    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "retrieval")
    workflow.add_edge("retrieval", "event_understanding")
    workflow.add_edge("event_understanding", "risk_assessment")
    workflow.add_edge("risk_assessment", "recommendation")
    workflow.add_edge("recommendation", END)
    return workflow.compile()
