import base64
from pydantic import BaseModel, ValidationError
from config import config
from services.llm_client import ProviderError, chat_model


class VisionResult(BaseModel):
    error_code: str | None = None
    serial_no: str | None = None
    visible_damage: str | None = None


def analyze_image(data: bytes, mime: str) -> VisionResult:
    if not config.llm_enabled:
        return VisionResult()
    url = f"data:{mime};base64,{base64.b64encode(data).decode()}"
    llm = chat_model(config.VISION_MODEL).with_structured_output(VisionResult, method="json_mode")
    prompt = ("Read this washing machine photo. Reply in JSON with keys error_code, serial_no, "
              "visible_damage. Use null for anything you cannot clearly see.")
    try:
        return llm.invoke([{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": url}},
        ]}])
    except ValidationError as exc:
        raise ProviderError(
            502,
            "Vision model returned an unreadable response. Try a clearer photo or describe the error code in text.",
        ) from exc
