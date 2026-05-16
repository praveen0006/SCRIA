from typing import Annotated, List, Optional
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

class Event(BaseModel):
    location: str
    event_type: str
    severity: str
    affected_routes: List[str]

class RiskReport(BaseModel):
    risk_score: float
    impact: str
    affected_entities: List[str]

class MitigationStrategy(BaseModel):
    action: str
    description: str

class AgentState(TypedDict):
    completed_tasks: List[str]
    logistics_mode: str
    origin: str
    destination: str
  # Added for Ships, Flights, Land
    plan: Optional[List[str]]
    raw_data: Optional[List[str]]
    structured_events: Optional[List[Event]]
    risk_reports: Optional[List[RiskReport]]
    recommendations: Optional[List[MitigationStrategy]]
