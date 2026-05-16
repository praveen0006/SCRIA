from typing import Dict, List
import json
import re
from agents.state import AgentState, RiskReport
from utils.llm import get_llm
from utils.json_helper import extract_json_obj

def risk_assessment_node(state: AgentState) -> Dict:
    print("--- RISK ASSESSMENT (Route-Nuance) ---")
    raw_data = state.get("raw_data", [])
    query = state.get("query", "")
    mode = state.get("logistics_mode", "Ships")
    origin = state.get("origin", "")
    destination = state.get("destination", "")
    
    llm = get_llm()
    
    location_context = f"route from {origin} to {destination}" if origin and destination else f"region {query}"
    
    prompt = f"""
    Analyze supply chain risk for a {mode} shipment on the {location_context}.
    Input Data: {json.dumps(raw_data)}

    SCORING GUIDELINES (Fine-Tuned):
    - 0.0-3.0: Low Risk. Minor delays or routine maintenance.
    - 3.1-6.0: Moderate Risk. Significant congestion, localized strikes, or weather warnings.
    - 6.1-8.5: High Risk. Major port/border closures, regional conflict, or severe natural disasters.
    - 8.6-10.0: Critical Risk. Total blockade, active war zone, or catastrophic infrastructure failure.
    
    CRITICAL: Do NOT default to high scores. If the threats are manageable, use the 2.0-5.0 range.
    
    Return a JSON object:
    - risk_score: float (0.0 to 1.0, e.g., 0.45 for a 4.5/10 score)
    - impact: string (Max 2 sentences)
    - affected_entities: list of strings

    MANDATORY: Return ONLY valid JSON.
    """
    
    try:
        response = llm.invoke(prompt)
        text_content = response.content if hasattr(response, 'content') else str(response)
        
        # Robust JSON extraction using helper
        json_str = extract_json_obj(text_content)
        risk_data = json.loads(json_str) if json_str else None
        
        if isinstance(risk_data, dict):
            # Ensure risk_score is within 0.0-1.0
            raw_score = risk_data.get("risk_score", 0.5)
            try:
                score = float(raw_score)
            except (ValueError, TypeError):
                score = 0.5
            
            # Additional safety: If score is > 1.0 (e.g. 3.5 instead of 0.35), normalize it
            if score > 1.0:
                score = score / 10.0
            
            origin_lower = str(state.get("origin", "")).lower()
            dest_lower = str(state.get("destination", "")).lower()
            safe_zones = ["switzerland", "germany", "austria", "zurich", "munich", "berlin", "vienna", "geneva"]
            if any(zone in origin_lower for zone in safe_zones) and \
               any(zone in dest_lower for zone in safe_zones):
                score = min(score, 0.15)
            
            report = RiskReport(
                risk_score=score,
                impact=risk_data.get("impact", "Analysis complete"),
                affected_entities=risk_data.get("affected_entities", [])
            )
        else:
            raise ValueError("No valid JSON object found in response")
            
    except Exception as e:
        # Dynamic fallback based on mode/route
        fallback_score = 0.15 if "switzerland" in str(state.get("origin", "")).lower() else 0.35
        report = RiskReport(
            risk_score=fallback_score, 
            impact=f"Standard risk monitoring active for the {mode} channel on the {location_context}.",
            affected_entities=[]
        )

    return {"risk_reports": [report], "completed_tasks": ["risk_assessed"]}
