import requests

OLLAMA_URL = "http://localhost:11434/api/generate"


def call_llm(prompt, model="llama3", temperature=0.1):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }
    )

    if response.status_code != 200:
        raise Exception("LLM call failed")

    return response.json()["response"]