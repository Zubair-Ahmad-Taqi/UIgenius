import logging
import time

import requests

logger = logging.getLogger(__name__)

_MAX_OUTPUT_TOKENS = 6144
_MAX_RETRIES = 3
_MODEL_MAPPING = {
    "gemini-flash": "gemini-2.5-flash",
    "gemini-pro": "gemini-2.5-pro",
}


def query_gemini(prompt: str, api_key: str, model: str = "gemini-2.5-flash", temperature: float = 0.7) -> str:
    """Query Google's Gemini API. Raises RuntimeError if all retries are exhausted."""
    actual_model = _MODEL_MAPPING.get(model, model)
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{actual_model}:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": max(0.7, min(1.0, temperature)),
            "maxOutputTokens": _MAX_OUTPUT_TOKENS,
            "topP": 0.9,
            "topK": 40,
            "candidateCount": 1,
        },
        "safetySettings": [
            {"category": "HARM_CATEGORY_HARASSMENT",        "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH",       "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        ],
    }

    for attempt in range(_MAX_RETRIES):
        try:
            logger.debug("Calling Gemini API, attempt %d/%d", attempt + 1, _MAX_RETRIES)
            response = requests.post(
                url,
                headers={"Content-Type": "application/json"},
                json=payload,
                timeout=60,
            )
            response.raise_for_status()
            result = response.json()

            candidates = result.get("candidates", [])
            if not candidates:
                logger.warning("No candidates in Gemini response (attempt %d)", attempt + 1)
                continue

            candidate = candidates[0]
            finish_reason = candidate.get("finishReason")
            if finish_reason in ("SAFETY", "RECITATION", "OTHER"):
                logger.warning("Gemini content filtered (reason: %s, attempt %d)", finish_reason, attempt + 1)
                if attempt < _MAX_RETRIES - 1:
                    time.sleep(1)
                    continue
                raise RuntimeError(f"Request blocked by Gemini safety filters (reason: {finish_reason})")

            parts = candidate.get("content", {}).get("parts", [])
            if parts and parts[0].get("text", "").strip():
                return parts[0]["text"].strip()

            logger.warning("Empty content in Gemini response (attempt %d)", attempt + 1)

        except requests.exceptions.Timeout:
            logger.error("Gemini API request timed out (attempt %d)", attempt + 1)
        except requests.exceptions.HTTPError as exc:
            logger.error("Gemini API HTTP error: %s (attempt %d)", exc, attempt + 1)
        except requests.exceptions.RequestException as exc:
            logger.error("Gemini API network error: %s (attempt %d)", exc, attempt + 1)

        if attempt < _MAX_RETRIES - 1:
            time.sleep(2)

    raise RuntimeError(f"Gemini API failed after {_MAX_RETRIES} attempts")
