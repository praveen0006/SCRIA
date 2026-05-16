from typing import Dict, List
import json
import re
from agents.state import AgentState, Event
from utils.llm import get_llm
from utils.json_helper import extract_json_list

def event_understanding_node(state: AgentState) -> Dict:
    print("--- EVENT UNDERSTANDING (Robust JSON) ---")
    raw_data = state.get("raw_data", [])
    if not raw_data:
        return {"structured_events": [], "completed_tasks": ["events_failed_no_data"]}

    llm = get_llm()
    prompt = f"""
    Analyze the following raw supply chain data and extract key disruptive events.
    Raw Data: {json.dumps(raw_data)}
    
    Return a list of events. For each event, provide:
    - location (string)
    - event_type (string, e.g., Flood, Strike, Geopolitical)
    - severity (High, Medium, Low)
    - affected_routes (list of strings)

    MANDATORY: Return ONLY a valid JSON list of objects. No preamble or explanation.
    """
    
    try:
        response = llm.invoke(prompt)
        text_content = response.content if hasattr(response, 'content') else str(response)
        
        # Robust JSON extraction
        json_match = re.search(r'\[.*\]', text_content, re.DOTALL) # Changed to look for list
        if json_match:
            events_data = json.loads(json_match.group())
            events = [Event(**e) for e in events_data]
        else:
            raise ValueError("No JSON list found in response")
    except Exception as e:
        print(f"Error parsing events: {e}")
        events = []

    return {"structured_events": events, "completed_tasks": ["events_structured"]}
