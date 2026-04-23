from llm.llm_client import call_llm
from llm.utils import safe_json_parse


def validate_docker_with_llm(compose_yaml, services):

    prompt = f"""
You are a DevOps Docker expert.

You MUST return ONLY valid JSON. No explanation.

Here is a generated docker-compose:

{compose_yaml}

And detected services:

{services}

Tasks:
1. Validate docker-compose correctness
2. Detect missing dependencies
3. Detect wrong DB links
4. Suggest improvements

Return STRICT JSON:
{{
  "valid": true,
  "issues": [],
  "fixes": []
}}
"""

    raw = call_llm(prompt)

    return safe_json_parse(raw)