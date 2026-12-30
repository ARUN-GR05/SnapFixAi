from functools import lru_cache
import httpx
from langchain_core.exceptions import OutputParserException
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from openai import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    OpenAIError,
    PermissionDeniedError,
    RateLimitError,
)
from config import config


class ProviderError(Exception):
    """Domain error carrying a safe HTTP status code and user-facing message."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


_PROVIDER_ERROR_MAP: tuple[tuple[type[Exception], int, str], ...] = (
    (AuthenticationError, 502, "Model provider rejected the API key. Check OPENAI_API_KEY in .env."),
    (PermissionDeniedError, 502, "Model provider denied access. Check your API key and model permissions."),
    (NotFoundError, 502, "Configured model or endpoint was not found. Check your model names and OPENAI_BASE_URL in .env."),
    (RateLimitError, 503, "Model provider rate limit or quota exceeded. Please try again shortly."),
    (APITimeoutError, 504, "Model provider request timed out. Please try again."),
    (APIConnectionError, 503, "Could not reach the model provider. Check OPENAI_BASE_URL and your network connection."),
    (BadRequestError, 502, "Model provider rejected the request parameters. Check your model configuration in .env."),
    (OutputParserException, 502, "Model returned an unexpected response format. Please try again."),
    (OpenAIError, 502, "Model provider request failed. Check your provider settings and try again."),
    (httpx.HTTPError, 503, "Network error while contacting the model provider. Please try again."),
)


def map_provider_error(exc: Exception) -> tuple[int, str]:
    """Translate provider/SDK exceptions into safe HTTP status codes and friendly messages."""
    if isinstance(exc, ProviderError):
        return exc.status_code, exc.detail
    for err_type, status_code, detail in _PROVIDER_ERROR_MAP:
        if isinstance(exc, err_type):
            return status_code, detail
    return 502, "Model provider request failed. Please try again."


@lru_cache(maxsize=16)
def _cached_chat_model(base_url: str, api_key: str, model_name: str, max_tokens: int | None) -> ChatOpenAI:
    kwargs: dict = {
        "base_url": base_url,
        "api_key": api_key,
        "model": model_name,
        "temperature": 0,
        "timeout": 15,
        "max_retries": 1,
    }
    if max_tokens is not None:
        kwargs["max_tokens"] = max_tokens
    return ChatOpenAI(**kwargs)


@lru_cache(maxsize=4)
def _cached_embedding_model(base_url: str, api_key: str, model_name: str) -> OpenAIEmbeddings:
    # check_embedding_ctx_length=False sends plain strings, which non-OpenAI providers expect
    return OpenAIEmbeddings(
        base_url=base_url,
        api_key=api_key,
        model=model_name,
        check_embedding_ctx_length=False,
        timeout=12,
        max_retries=1,
        retry_max_seconds=2,
    )


def chat_model(model: str | None = None, max_tokens: int | None = None) -> ChatOpenAI:
    return _cached_chat_model(config.OPENAI_BASE_URL, config.OPENAI_API_KEY, model or config.CHAT_MODEL, max_tokens)


def embedding_model() -> OpenAIEmbeddings:
    return _cached_embedding_model(config.OPENAI_BASE_URL, config.OPENAI_API_KEY, config.EMBEDDING_MODEL)
