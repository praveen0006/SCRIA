from typing import Dict
from agents.state import AgentState

def planner_node(state: AgentState) -> Dict:
    print("--- PLANNER ---")
    query = state.get("query", "")
    plan = [
        "Fetch latest global events related to " + query,
        "Filter events for supply chain relevance",
        "Map events to logistics nodes",
        "Estimate disruption probability",
        "Recommend mitigation"
    ]
    return {"plan": plan, "completed_tasks": ["plan_created"]}
