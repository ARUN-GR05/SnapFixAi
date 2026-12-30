from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pypdf.errors import PdfReadError
from auth.security import require_admin
from config import config
from services.rag_service import ingest_pdf

router = APIRouter(prefix="/api/manuals", tags=["manuals"])


@router.post("/upload", dependencies=[Depends(require_admin)])
def upload(file: UploadFile = File(...)):
    if not config.llm_enabled:
        raise HTTPException(503, "Set OPENAI_API_KEY to embed manuals")
    data = file.file.read(20 * 1024 * 1024 + 1)
    if len(data) > 20 * 1024 * 1024 or not data.startswith(b"%PDF"):
        raise HTTPException(415, "Upload a PDF up to 20 MB")
    try:
        chunks = ingest_pdf(data, file.filename or "manual.pdf")
    except PdfReadError as exc:
        raise HTTPException(422, "Could not read PDF file. Make sure it is a valid, unencrypted PDF.") from exc
    if chunks == 0:
        raise HTTPException(422, "No readable text found in this PDF (it may contain only scanned images).")
    return {"chunks": chunks}
