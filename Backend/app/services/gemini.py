import json
import re
import httpx
from fastapi import HTTPException
from app.config import settings

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

async def generate_text(prompt: str, temperature: float = 0.4) -> str:
    if not settings.gemini_api_key:
        raise HTTPException(status_code=503, detail="AI is not configured. Add GEMINI_API_KEY to backend .env.")
    url = GEMINI_URL.format(model=settings.gemini_model)
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature, "maxOutputTokens": 8192}
    }
    try:
        async with httpx.AsyncClient(timeout=75) as client:
            response = await client.post(url, params={"key": settings.gemini_api_key}, json=payload)
        if response.status_code >= 400:
            detail = "The AI provider rejected the request."
            try:
                detail = response.json().get("error", {}).get("message", detail)
            except Exception:
                pass
            raise HTTPException(status_code=502, detail=f"AI provider error: {detail}")
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Studix AI took too long to respond. Please try again.")
    except (KeyError, IndexError, TypeError):
        raise HTTPException(status_code=502, detail="AI provider returned an empty or unsupported response.")

def extract_json(text: str):
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.I)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.S)
        if not match:
            raise HTTPException(status_code=502, detail="AI returned an invalid structured response. Please retry.")
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            raise HTTPException(status_code=502, detail="AI returned invalid JSON. Please retry.")
