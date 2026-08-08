from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.analyzers.sip import analyze_sip_log
from app.config import ALLOWED_CONTENT_TYPES, ALLOWED_SUFFIXES, MAX_UPLOAD_BYTES
from app.schemas import AnalysisResponse

router = APIRouter(prefix="/api")


def _error(status_code: int, code: str, message: str) -> HTTPException:
    return HTTPException(status_code=status_code, detail={"code": code, "message": message})


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_log(file: UploadFile = File(...)) -> AnalysisResponse:
    filename = Path(file.filename or "").name
    suffix = Path(filename).suffix.lower()
    if not filename or suffix not in ALLOWED_SUFFIXES:
        raise _error(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "UNSUPPORTED_FILE_TYPE",
            "Upload a plain-text .log or .txt file.",
        )
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise _error(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "UNSUPPORTED_CONTENT_TYPE",
            "The uploaded file must use a plain-text content type.",
        )

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    if not content:
        raise _error(status.HTTP_400_BAD_REQUEST, "EMPTY_FILE", "The uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise _error(
            status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            "FILE_TOO_LARGE",
            "The uploaded file exceeds the 5 MB limit.",
        )
    if b"\x00" in content:
        raise _error(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "BINARY_FILE",
            "The uploaded file appears to contain binary data.",
        )
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise _error(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "UNSUPPORTED_ENCODING",
            "The uploaded file must be UTF-8 text.",
        ) from exc

    result = analyze_sip_log(filename, text)
    if result.metadata.sip_messages_detected == 0:
        raise _error(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "NO_SIP_MESSAGES",
            "No recognizable SIP messages were found in the uploaded file.",
        )
    return result
