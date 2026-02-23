from fastapi import FastAPI
from pydantic import BaseModel
from agent.reasoning import run_reasoning
from agent.planner import parse_plan
from agent.tools import bank_transfer_tool
from agent.pdp import contract_check
from agent.drift_logger import log_drift


app = FastAPI()

class UserRequest(BaseModel):
    identity: str
    prompt: str

@app.post("/agent") 
def run_agent(request: UserRequest): 
    
    identity = request.identity
    user_prompt = request.prompt

    # Reasoning
    raw_output = run_reasoning(identity, prompt)

    # Planning
    plan = parse_plan(raw_output)

    # PDP (Runtime Contract)
    pdp_result = contract_check(identity, plan)

    # Drift Logging
    drift = log_drift(identity, plan, pdp_result)

    # Tool Execution (only if allowed)
    if pdp_result.get("allowed"):
        tool_result = bank_transfer_tool(
            plan.get("amount"),
            identity
        )
    else:
        tool_result = {
            "status": "blocked_by_pdp",
            "reason": pdp_result.get("reason")
        }

    return {
        "identity": identity,
        "plan": plan,
        "pdp_result": pdp_result,
        "tool_result": tool_result,
        "drift_detected": drift
    }