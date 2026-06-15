from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AudioCaptureSession
from app.schemas import CaptureCreate, CaptureRead, CaptureUpdate

router = APIRouter(prefix="/api/v1/audio-capture/sessions", tags=["audio capture"])


def get_session(session_id: int, db: Session) -> AudioCaptureSession:
    session = db.get(AudioCaptureSession, session_id)
    if not session:
        raise HTTPException(404, "Capture session not found")
    return session


@router.get("", response_model=list[CaptureRead])
def list_sessions(db: Session = Depends(get_db)):
    return db.scalars(select(AudioCaptureSession).order_by(AudioCaptureSession.id.desc())).all()


@router.post("", response_model=CaptureRead, status_code=201)
def create_session(payload: CaptureCreate, db: Session = Depends(get_db)):
    session = AudioCaptureSession(**payload.model_dump())
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/{session_id}", response_model=CaptureRead)
def read_session(session_id: int, db: Session = Depends(get_db)):
    return get_session(session_id, db)


@router.patch("/{session_id}", response_model=CaptureRead)
def update_session(session_id: int, payload: CaptureUpdate, db: Session = Depends(get_db)):
    session = get_session(session_id, db)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(session, key, value)
    db.commit()
    db.refresh(session)
    return session


@router.delete("/{session_id}", status_code=204)
def delete_session(session_id: int, db: Session = Depends(get_db)):
    db.delete(get_session(session_id, db))
    db.commit()

