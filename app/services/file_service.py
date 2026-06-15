import re
import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile

from app.database import UPLOAD_DIR

ALLOWED_EXTENSIONS = {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"}


def safe_filename(filename: str) -> str:
    path = Path(filename)
    stem = re.sub(r"[^A-Za-z0-9_-]+", "-", path.stem).strip("-") or "audio"
    return f"{stem[:80]}-{uuid4().hex[:12]}{path.suffix.lower()}"


def save_upload(upload: UploadFile) -> tuple[Path, int, str]:
    extension = Path(upload.filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise HTTPException(415, f"Unsupported audio format. Allowed: {allowed}")

    destination = UPLOAD_DIR / safe_filename(upload.filename or f"audio{extension}")
    with destination.open("wb") as output:
        shutil.copyfileobj(upload.file, output)
    return destination, destination.stat().st_size, extension

