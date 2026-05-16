import json
import re
from typing import Dict
from agents.state import AgentState
from utils.vector_store import query_vector_db
from utils.llm import get_llm

def retrieval_node(state: AgentState) -> Dict:
    print("--- RETRIEVAL (Route-Specific) ---")
    query = state.get("query", "")
    mode = state.get("logistics_mode", "Ships")
    origin = state.get("origin", "")
    destination = state.get("destination", "")
    
    llm = get_llm()
    
    location_context = f"route from {origin} to {destination}" if origin and destination else f"region {query}"
    
    # RAG Step 1: Vector search internal logistics
    try:
        relevant_docs = query_vector_db(query if query else f"{origin} {destination}", k=2)
        internal_context = [doc.page_content for doc in relevant_docs]
    except Exception:
        internal_context = []

    prompt = f"""
    Acting as a Supply Chain Intelligence Officer, generate 3-5 simulated, highly realistic threat events for a {mode} shipment on the {location_context}.
    Return the result as a JSON list of strings.
    Each string should include: [Category] Description (Location).
    
    Example: ["Weather: Severe monsoon flooding near Mumbai port.", "Geopolitics: Port workers strike in Dubai."]
    
    MANDATORY: Return ONLY a valid JSON list of strings. No preamble.
    """
    
    try:
        response = llm.invoke(prompt)
        content = response.content if hasattr(response, 'content') else str(response)
        
        # Robust JSON extraction
        json_match = re.search(r'\[.*\]', content, re.DOTALL)
        if json_match:
            external_data = json.loads(json_match.group())
        else:
            # Fallback to line parsing if JSON fails
            lines = [line.strip("- ") for line in content.strip().split("\n") if len(line.strip()) > 5]
            external_data = lines[:5]
            
    except Exception as e:
        print(f"--- THREAT GENERATION FALLBACK for {location_context}: {e} ---")
        external_data = [
            f"Advisory: Monitoring potential {mode} disruptions along the {location_context}.",
            f"Security: Routine surveillance active for transit points on the {location_context}."
        ]

    # Combine internal historical data with new dynamic threats
    # Label them clearly for the next node
    labeled_internal = [f"[HISTORICAL DATA] {doc}" for doc in internal_context]
    labeled_external = [f"[LIVE INTELLIGENCE] {doc}" for doc in external_data]
    
    raw_data = labeled_internal + labeled_external
    return {"raw_data": raw_data, "completed_tasks": ["data_retrieved"]}
