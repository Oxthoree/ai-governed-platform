import uuid
from schemas import ExecutionPlan, PlanDetails

def convert_intent_to_plan(intent: str) -> ExecutionPlan:
    exec_id = str(uuid.uuid4())
    
    intent_lower = intent.lower()
    
    if "delete" in intent_lower or "hapus" in intent_lower:
        return ExecutionPlan(
            execution_id=exec_id,
            plan=PlanDetails(
                action="delete_files",
                parameters={"path": "/var/log"}
            ),
            risk_score=9
        )
    elif "restart" in intent_lower and "nginx" in intent_lower:
        return ExecutionPlan(
            execution_id=exec_id,
            plan=PlanDetails(
                action="restart_service",
                parameters={"service_name": "nginx"}
            ),
            risk_score=3
        )
    
    return ExecutionPlan(
        execution_id=exec_id,
        plan=PlanDetails(
            action="unknown_action",
            parameters={}
        ),
        risk_score=10
    )
