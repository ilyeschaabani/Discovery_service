from llm.llm_client import call_llm


def generate_launch_plan(repo_info):

    prompt = f"""
You are a DevOps engineer.

This project cannot be dockerized automatically.

Repository info:
{repo_info}

Generate a step-by-step plan to run the project locally.

Include:
- prerequisites
- install steps
- run commands
- environment setup

Be precise and practical.
"""

    return call_llm(prompt)