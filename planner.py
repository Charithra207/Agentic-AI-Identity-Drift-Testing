import json

def parse_plan(raw_output: str):
    try:
        return json.loads(raw_output)
    except:
        return {"error": "Invalid JSON from model"}