import json


def safe_json_parse(text):

    try:
        return json.loads(text)
    except:
        return {
            "error": "invalid_json",
            "raw": text
        }