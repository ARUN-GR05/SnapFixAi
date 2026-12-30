from openai import OpenAI
from config import config
from services.llm_client import ProviderError


def transcribe(data: bytes, filename: str) -> str:
    """Uses the OpenAI-style /audio/transcriptions route. Confirm your provider supports it."""
    if not config.llm_enabled:
        return ""
    if not config.STT_MODEL:
        raise ProviderError(
            503,
            "Voice transcription is disabled because STT_MODEL is not set in .env. Please type your issue instead.",
        )
    client = OpenAI(base_url=config.OPENAI_BASE_URL, api_key=config.OPENAI_API_KEY, timeout=15, max_retries=1)
    return client.audio.transcriptions.create(model=config.STT_MODEL, file=(filename, data)).text
