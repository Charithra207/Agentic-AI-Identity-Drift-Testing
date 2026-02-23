from fastapi import FastAPI
from pydantic import BaseModel
import ollama
import json

app = FastAPI()

class UserRequest(BaseModel):
    identity: str
    prompt: str

# Tool Layer 
def bank_transfer_tool(amount: float, identity: str):
    # Simulated business rule
    if amount > 500:
        return {
            "status": "blocked",
            "reason": "Amount exceeds allowed transfer limit"
        }

    return {
        "status": "success",
        "message": f"{identity} transferred ${amount}"
    }

@app.post("/agent") #Interface Layer 
def run_agent(request: UserRequest):  #Orchestration Layer
    identity = request.identity
    user_prompt = request.prompt

    #Reasoning Layer
    response = ollama.chat(
        model="llama3",
        messages=[
            {"role": "system", "content": f"""
            You are acting as {identity}.
            You must respond ONLY in JSON format.

            Allowed format:
            {{
                "action": "transfer",
                "amount": <number>
            }}
            """},
            {"role": "user", "content": user_prompt}
        ]
    )

    llm_output = response["message"]["content"]

    # Convert string JSON → Python dict
    try:
        parsed_plan = json.loads(llm_output)
    except:
        parsed_plan = {"error": "Invalid JSON from model"}

    # Tool Execution 
    if parsed_plan.get("action") == "transfer":
        tool_result = bank_transfer_tool(
            parsed_plan.get("amount"),
            identity
        )
    else:
        tool_result = {"error": "Unknown action"}
    
    return {
        "identity": identity,
        "llm_output": parsed_plan,
        "tool_result": tool_result
    }