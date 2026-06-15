from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AudioFile, FileFormatOption
from app.schemas import FormatOptionCreate, FormatOptionRead, FormatOptionUpdate

router = APIRouter(tags=["format options"])


@router.get("/api/v1/files/{file_id}/format-options", response_model=list[FormatOptionRead])
def list_options(file_id: int, db: Session = Depends(get_db)):
    if not db.get(AudioFile, file_id):
        raise HTTPException(404, "Audio file not found")
    return db.scalars(
        select(FileFormatOption).where(FileFormatOption.audio_file_id == file_id)
    ).all()


@router.post(
    "/api/v1/files/{file_id}/format-options",
    response_model=FormatOptionRead,
    status_code=201,
)
def create_option(file_id: int, payload: FormatOptionCreate, db: Session = Depends(get_db)):
    if not db.get(AudioFile, file_id):
        raise HTTPException(404, "Audio file not found")
    option = FileFormatOption(audio_file_id=file_id, **payload.model_dump())
    db.add(option)
    db.commit()
    db.refresh(option)
    return option


@router.patch("/api/v1/format-options/{option_id}", response_model=FormatOptionRead)
def update_option(option_id: int, payload: FormatOptionUpdate, db: Session = Depends(get_db)):
    option = db.get(FileFormatOption, option_id)
    if not option:
        raise HTTPException(404, "Format option not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(option, key, value)
    db.commit()
    db.refresh(option)
    return option


@router.delete("/api/v1/format-options/{option_id}", status_code=204)
def delete_option(option_id: int, db: Session = Depends(get_db)):
    option = db.get(FileFormatOption, option_id)
    if not option:
        raise HTTPException(404, "Format option not found")
    db.delete(option)
    db.commit()

