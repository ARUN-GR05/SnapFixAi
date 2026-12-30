from typing import TypedDict


class AgentState(TypedDict, total=False):
    text: str
    image: tuple[bytes, str]   # (data, mime)
    audio: tuple[bytes, str]   # (data, filename)
    query: str
    error_code: str | None
    serial_no: str | None
    urgency: str
    docs: list[dict]
    relevant: bool
    retries: int
    tools: dict
    answer: str
    trace: list[str]
