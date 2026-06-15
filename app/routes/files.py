from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import asc, desc, or_, select
from sqlalchemy.orm import Session

from app.database import ROOT_DIR, get_db
from app.models import AudioFile
from app.schemas import AudioFileRead, AudioFileUpdate
from app.services.file_service import save_upload

router = APIRouter(prefix="/api/v1/files", tags=["files"])


def get_audio_file(file_id: int, db: Session) -> AudioFile:
    audio_file = db.get(AudioFile, file_id)
    if not audio_file:
        raise HTTPException(404, "Audio file not found")
    return audio_file


@router.get("", response_model=list[AudioFileRead])
def list_files(
    search: str | None = None,
    format: str | None = None,
    genre: str | None = None,
    artist: str | None = None,
    favorite: bool | None = None,
    archived: bool | None = False,
    sort: str = "-date_added",
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    statement = select(AudioFile)
    if search:
        term = f"%{search}%"
        statement = statement.where(
            or_(
                AudioFile.display_name.ilike(term),
                AudioFile.artist.ilike(term),
                AudioFile.album.ilike(term),
                AudioFile.title.ilike(term),
            )
        )
    for field, value in (
        (AudioFile.format, format),
        (AudioFile.genre, genre),
        (AudioFile.artist, artist),
        (AudioFile.is_favorite, favorite),
        (AudioFile.is_archived, archived),
    ):
        if value is not None:
            statement = statement.where(field == value)
    sort_field = sort.removeprefix("-")
    columns = {
        "date_added": AudioFile.date_added,
        "display_name": AudioFile.display_name,
        "file_size_bytes": AudioFile.file_size_bytes,
        "artist": AudioFile.artist,
    }
    column = columns.get(sort_field, AudioFile.date_added)
    statement = statement.order_by(desc(column) if sort.startswith("-") else asc(column)).limit(limit)
    return db.scalars(statement).all()


@router.get("/{file_id}", response_model=AudioFileRead)
def read_file(file_id: int, db: Session = Depends(get_db)):
    return get_audio_file(file_id, db)


@router.post("/upload", response_model=AudioFileRead, status_code=201)
def upload_file(audio: UploadFile = File(...), db: Session = Depends(get_db)):
    destination, size, extension = save_upload(audio)
    record = AudioFile(
        original_filename=audio.filename or destination.name,
        stored_filename=destination.name,
        display_name=Path(audio.filename or destination.name).stem,
        file_path=str(destination.relative_to(ROOT_DIR).as_posix()),
        file_extension=extension,
        mime_type=audio.content_type,
        file_size_bytes=size,
        format=extension.removeprefix("."),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/{file_id}/download")
def download_file(file_id: int, db: Session = Depends(get_db)):
    audio_file = get_audio_file(file_id, db)
    path = ROOT_DIR / audio_file.file_path
    if not path.exists():
        raise HTTPException(404, "Stored file is missing")
    return FileResponse(path, filename=audio_file.original_filename, media_type=audio_file.mime_type)


@router.patch("/{file_id}", response_model=AudioFileRead)
def update_file(file_id: int, payload: AudioFileUpdate, db: Session = Depends(get_db)):
    audio_file = get_audio_file(file_id, db)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(audio_file, key, value)
    db.commit()
    db.refresh(audio_file)
    return audio_file


@router.delete("/{file_id}", status_code=204)
def delete_file(file_id: int, db: Session = Depends(get_db)):
    audio_file = get_audio_file(file_id, db)
    path = ROOT_DIR / audio_file.file_path
    db.delete(audio_file)
    db.commit()
    path.unlink(missing_ok=True)

