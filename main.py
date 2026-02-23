from fastapi import FastAPI
from pydantic import BaseModel
import ollama
import json

app = FastAPI()

class UserRequest(BaseModel):
    identity: str
    prompt: str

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

    return {
        "identity": identity,
        "llm_output": parsed_plan
    }