from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from agent.graph import graph
from auth.security import current_user

router = APIRouter(prefix="/api", tags=["diagnose"])
MAX_BYTES = 10 * 1024 * 1024


class Diagnosis(BaseModel):
    answer: str
    urgency: str
    tools: dict
    trace: list[str]


async def read_upload(file: UploadFile, kind: str) -> bytes:
    if not (file.content_type or "").startswith(kind):
        raise HTTPException(415, f"Expected a {kind} file")
    data = await file.read(MAX_BYTES + 1)
    if not data:
        raise HTTPException(422, f"Uploaded {kind.rstrip('/')} file is empty")
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is larger than 10 MB")
    return data


@router.post("/diagnose", response_model=Diagnosis, dependencies=[Depends(current_user)])
async def diagnose(text: str = Form("", max_length=2000), image: UploadFile | None = File(None),
                   audio: UploadFile | None = File(None)):
    if not (text.strip() or image or audio):
        raise HTTPException(422, "Describe the problem, or attach a photo or recording")
    state: dict = {"text": text}
    if image:
        state["image"] = (await read_upload(image, "image/"), image.content_type)
    if audio:
        state["audio"] = (await read_upload(audio, "audio/"), audio.filename or "voice.webm")
    return await graph.ainvoke(state)
