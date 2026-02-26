from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class ExecutionRequest(BaseModel):
    intent: str = Field(..., description="Natural language intent for the execution")

class PlanDetails(BaseModel):
    action: str
    parameters: Dict[str, Any]

class ExecutionPlan(BaseModel):
    execution_id: str
    plan: PlanDetails
    risk_score: int

class AgentResponse(BaseModel):
    agent_id: str
    execution_id: str
    status: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
