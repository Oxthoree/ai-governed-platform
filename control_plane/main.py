import json
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from typing import Dict

from schemas import ExecutionRequest, AgentResponse
from llm_mock import convert_intent_to_plan
from policy import validate_plan, PolicyViolationError
from logging_config import logger

app = FastAPI(title="AI-Governed Execution Platform")

connected_agents: Dict[str, WebSocket] = {}

@app.post("/execute")
async def execute_intent(request: ExecutionRequest):
    try:
        execution_plan = convert_intent_to_plan(request.intent)
    except Exception as e:
        logger.error("Failed to generate plan", extra={"extra_info": {"error": str(e)}})
        raise HTTPException(status_code=500, detail="Failed to generate execution plan")

    extra_log_info = {
        "execution_id": execution_plan.execution_id,
        "action": execution_plan.plan.action,
        "risk_score": execution_plan.risk_score
    }

    try:
        validate_plan(execution_plan)
        logger.info("Plan passed policy validation", extra={"extra_info": extra_log_info})
    except PolicyViolationError as e:
        extra_log_info["status"] = "policy_rejected"
        logger.warning(f"Policy violation: {str(e)}", extra={"extra_info": extra_log_info})
        raise HTTPException(status_code=403, detail=f"Policy Check Failed: {str(e)}")

    if not connected_agents:
        extra_log_info["status"] = "no_agent_available"
        logger.error("No active agents to execute plan", extra={"extra_info": extra_log_info})
        raise HTTPException(status_code=503, detail="No available agents")

    agent_id = list(connected_agents.keys())[0]
    websocket = connected_agents[agent_id]
    
    agent_payload = {
        "execution_id": execution_plan.execution_id,
        "action": execution_plan.plan.action,
        "parameters": execution_plan.plan.parameters
    }
    
    extra_log_info["status"] = "dispatched"
    extra_log_info["agent_id"] = agent_id
    logger.info("Dispatching execution to agent", extra={"extra_info": extra_log_info})
    
    try:
        await websocket.send_json(agent_payload)
    except Exception as e:
        logger.error("Failed to send execution to agent", extra={"extra_info": extra_log_info})
        raise HTTPException(status_code=500, detail="Failed to dispatch to agent")

    plan_dict = json.loads(execution_plan.json())

    return {
        "message": "Execution dispacthed successfully",
        "execution_id": execution_plan.execution_id,
        "agent_id": agent_id,
        "plan": plan_dict
    }

@app.websocket("/ws/{agent_id}")
async def websocket_endpoint(websocket: WebSocket, agent_id: str):
    await websocket.accept()
    connected_agents[agent_id] = websocket
    logger.info("Agent connected", extra={"extra_info": {"agent_id": agent_id, "status": "connected"}})
    
    try:
        while True:
            data = await websocket.receive_text()
            try:
                response = AgentResponse.parse_raw(data) if hasattr(AgentResponse, "parse_raw") else AgentResponse.model_validate_json(data)
                
                log_info = {
                    "execution_id": response.execution_id,
                    "agent_id": response.agent_id,
                    "status": response.status
                }
                if response.error:
                    log_info["error"] = response.error
                logger.info("Received execution result", extra={"extra_info": log_info})
            except Exception as e:
                logger.error("Failed to parse agent response", extra={"extra_info": {"agent_id": agent_id, "raw_data": data, "error": str(e)}})
    except WebSocketDisconnect:
        logger.info("Agent disconnected", extra={"extra_info": {"agent_id": agent_id, "status": "disconnected"}})
        if agent_id in connected_agents:
            del connected_agents[agent_id]
