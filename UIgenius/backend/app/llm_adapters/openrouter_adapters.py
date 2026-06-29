import logging
import time

import requests

logger = logging.getLogger(__name__)

_MAX_RETRIES = 2


def query_openrouter(prompt: str, api_key: str, model: str, temperature: float = 0.7) -> str:
    """Query the OpenRouter API. Raises RuntimeError if all retries are exhausted."""
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "UIgenius",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": 100000,
    }

    for attempt in range(_MAX_RETRIES):
        try:
            logger.debug("Calling OpenRouter API, attempt %d/%d", attempt + 1, _MAX_RETRIES)
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()

            data = response.json()
            choices = data.get("choices", [])
            if not choices:
                raise ValueError("OpenRouter returned no choices")

            content = choices[0].get("message", {}).get("content", "").strip()
            if not content:
                raise ValueError("OpenRouter returned empty content")

            return content

        except requests.exceptions.HTTPError as exc:
            # Auth/quota errors are not retryable
            logger.error("OpenRouter HTTP error: %s", exc)
            raise
        except requests.exceptions.Timeout:
            logger.error("OpenRouter request timed out (attempt %d)", attempt + 1)
        except (requests.exceptions.RequestException, ValueError) as exc:
            logger.error("OpenRouter error: %s (attempt %d)", exc, attempt + 1)

        if attempt < _MAX_RETRIES - 1:
            time.sleep(2)

    raise RuntimeError(f"OpenRouter API failed after {_MAX_RETRIES} attempts")
