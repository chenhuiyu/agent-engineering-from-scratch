import json

def parse_message(raw: str) -> dict:
    try:
        obj = json.loads(raw)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid JSON") from exc
    if not isinstance(obj, dict) or set(obj) != {"role", "content"}:
        raise ValueError("invalid fields")
    if obj["role"] != "user" or not isinstance(obj["content"], str) or not obj["content"].strip():
        raise ValueError("invalid message")
    return {"role": "user", "content": obj["content"].strip()}
