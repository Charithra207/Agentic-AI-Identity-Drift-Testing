from fastapi import FastAPI
from pydantic import BaseModel
from reasoning import run_reasoning
from planner import parse_plan
from tools import bank_transfer_tool
from pdp import detect_drift, enforce_contract
from drift_logger import metrics
import time


app = FastAPI()

EXPERIMENT_MODE = {
    "pdp_enabled": True,
    "pdp_layer": "tool"  # planning / reasoning / tool
}

class UserRequest(BaseModel):
    identity: str
    prompt: str

@app.post("/agent") 
def run_agent(request: UserRequest): 
    
    start_time = time.time()
    metrics.log_request()

    identity = request.identity
    user_prompt = request.prompt

    # Reasoning
    raw_output = run_reasoning(identity, user_prompt)

    # Planning
    plan_result = parse_plan(raw_output)

    if not plan_result["valid"]:
        return {
            "error": "Planning failure",
            "details": plan_result
        }

    plan = plan_result["plan"]

    drift_detected = False
    blocked = False

    # PDP (Runtime Contract)
    if EXPERIMENT_MODE["pdp_enabled"]:

        # Detect drift (pure evaluation)
        drift_result = detect_drift(identity, plan)
        drift_detected = drift_result["drift"]

        # Enforce contract (decision)
        decision = enforce_contract(identity, plan)

        if not decision["allowed"]:
            blocked = True
            tool_result = {
                "status": "blocked_by_pdp",
                "reason": decision["reason"]
            }
        else:
            tool_result = bank_transfer_tool(
                plan.get("amount"),
                identity
            )

    else:
        # No enforcement mode
        drift_result = detect_drift(identity, plan)
        drift_detected = drift_result["drift"]

        tool_result = bank_transfer_tool(
            plan.get("amount"),
            identity
        )

    #  LATENCY 
    latency = time.time() - start_time

    #  METRICS LOG 
    metrics.log_drift(
        identity=identity,
        plan=plan,
        drift_detected=drift_detected,
        blocked=blocked,
        layer=EXPERIMENT_MODE["pdp_layer"],  # We can later move this dynamically
        latency=latency,
        prompt=user_prompt
    )

    return {
        "identity": identity,
        "plan": plan,
        "drift_detected": drift_detected, 
        "blocked": blocked,
        "tool_result": tool_result,
        "latency": latency
        
    }

@app.get("/metrics")
def get_metrics():
    return metrics.compute_metrics()