import json

import httpx

from config import settings


def complete_json(system: str, user: str) -> dict:
    if not settings.llm_api_key:
        raise RuntimeError("LLM_API_KEY is not configured. Add your model provider key to .env and retry.")
    url = settings.llm_base_url.rstrip("/") + "/chat/completions"
    response = httpx.post(
        url,
        headers={"Authorization": f"Bearer {settings.llm_api_key}"},
        json={
            "model": settings.llm_model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        },
        timeout=120,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    return json.loads(content)
