from schemas import ExecutionPlan
from logging_config import logger

ALLOWED_ACTIONS = {
    "restart_service": {"max_risk": 5},
    "fetch_logs": {"max_risk": 2}
}

class PolicyViolationError(Exception):
    pass

def validate_plan(plan: ExecutionPlan):
    """
    Enforces risk and action boundaries locally before dispatching to edge agents.
    """
    action = plan.plan.action
    risk = plan.risk_score
    
    if action not in ALLOWED_ACTIONS:
        raise PolicyViolationError(f"Action '{action}' is not in the whitelist.")
        
    max_allowed_risk = ALLOWED_ACTIONS[action]["max_risk"]
    if risk > max_allowed_risk:
        raise PolicyViolationError(f"Risk score {risk} exceeds maximum allowed ({max_allowed_risk}) for action '{action}'.")
        
    if action == "restart_service":
        service = plan.plan.parameters.get("service_name")
        if service not in ["nginx", "apache2"]:
            raise PolicyViolationError(f"Target service '{service}' is not authorized for restart.")
            
    return True
