import time
from django.conf import settings
from google import genai


def get_gemini_client():
    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing.")

    return genai.Client(api_key=settings.GEMINI_API_KEY)


def generate_text(prompt: str, retries: int = 2) -> str:
    client = get_gemini_client()

    last_error = None

    for attempt in range(retries + 1):
        try:
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
            )

            return response.text or ""

        except Exception as exc:
            last_error = exc
            error_text = str(exc)

            if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:
                wait_seconds = 10 * (attempt + 1)
                time.sleep(wait_seconds)
                continue

            raise exc

    raise RuntimeError(f"LLM quota/rate limit exceeded: {last_error}")
