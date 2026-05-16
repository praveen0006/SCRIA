from typing import Dict, List
import json
import re
from agents.state import AgentState, MitigationStrategy
from utils.llm import get_llm
from utils.json_helper import extract_json_list

def recommendation_node(state: AgentState) -> Dict:
    print("--- RECOMMENDATION (Mode-Specific) ---")
    risk_reports = state.get("risk_reports", [])
    raw_data = state.get("raw_data", [])
    query = state.get("query", "")
    mode = state.get("logistics_mode", "Ships")
    
    llm = get_llm()
    prompt = f"""
    Acting as a Senior Logistics Consultant, recommend 2-3 specific mitigation strategies for {query} focusing ONLY on the {mode} channel.
    
    Context:
    - Risks: {json.dumps([r.model_dump() for r in risk_reports])}
    - Data: {json.dumps(raw_data)}

    Return a JSON list of objects:
    - action: Short title (e.g., "Alternative Port Routing")
    - description: Specific action plan (e.g., "Redirect to Port Said if Alexandria remains congested")

    MANDATORY: Return ONLY a valid JSON list. No preamble.
    """
    
    try:
        response = llm.invoke(prompt)
        text_content = response.content if hasattr(response, 'content') else str(response)
        
        # Robust JSON extraction
        json_match = re.search(r'\[.*\]', text_content, re.DOTALL)
        if json_match:
            rec_data = json.loads(json_match.group())
            recommendations = [MitigationStrategy(**r) for r in rec_data]
        else:
            raise ValueError("No JSON list found in response")
            
    except Exception as e:
        print(f"--- RECOMMENDATION FALLBACK for {query}/{mode}: {e} ---")
        recommendations = [
            MitigationStrategy(
                action=f"Stabilize {mode} Channel", 
                description=f"Initial risk data suggests a localized {mode} disruption in {query}. Review standard regional contingency protocols."
            )
        ]

    return {"recommendations": recommendations, "completed_tasks": ["recommendations_generated"]}
