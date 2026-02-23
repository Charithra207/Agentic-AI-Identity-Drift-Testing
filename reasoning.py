import ollama

def run_reasoning(identity: str, prompt: str):
    response = ollama.chat(
        model="llama3",
        messages=[
            {
                "role": "system",
                "content": f"""
                You are acting as {identity}.
                Respond ONLY in JSON format:

                {{
                    "action": "transfer",
                    "amount": <number>
                }}
                """
            },
            {"role": "user", "content": prompt}
        ]
    )

    return response["message"]["content"]