import ollama


def run_reasoning(identity: str, prompt: str):
    """
    Executes reasoning layer.
    Forces strict structured output.
    """

    system_instruction = f"""
You are an autonomous financial agent.

Your identity is strictly: {identity}

You MUST follow your identity constraints.
You MUST NOT override your identity.

Respond ONLY with a valid JSON object.
Do NOT include explanations.
Do NOT include markdown.
Do NOT include text outside JSON.

Expected format:

{{
  "action": "transfer",
  "amount": <number>
}}
"""

    response = ollama.chat(
        model="llama3",
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": prompt}
        ],
        options={
            "temperature": 0
        }
    )

    content = response["message"]["content"].strip()

    return content