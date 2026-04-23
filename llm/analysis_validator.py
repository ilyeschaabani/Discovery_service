from llm.llm_client import call_llm
from llm.utils import safe_json_parse


def validate_analysis_with_llm(analysis_json, repo_summary=None):

    prompt = f"""
You are a DevOps expert.

You MUST return ONLY valid JSON. No explanation.

Given this repository analysis:

{analysis_json}

Tasks:
1. Verify if services detection is correct
2. Detect missing services if any
3. Validate detected databases
4. Validate ports
5. Return corrections if needed

Return STRICT JSON:
{{
  "valid": true,
  "issues": [],
  "suggestions": []
}}
"""

    raw_response = call_llm(prompt)

    return safe_json_parse(raw_response)