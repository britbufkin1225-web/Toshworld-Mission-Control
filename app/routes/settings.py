from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import SoundSetting
from app.schemas import SoundSettingCreate, SoundSettingRead, SoundSettingUpdate

router = APIRouter(prefix="/api/v1/sound-settings", tags=["sound settings"])


def get_setting(setting_id: int, db: Session) -> SoundSetting:
    setting = db.get(SoundSetting, setting_id)
    if not setting:
        raise HTTPException(404, "Sound setting not found")
    return setting


@router.get("", response_model=list[SoundSettingRead])
def list_settings(db: Session = Depends(get_db)):
    return db.scalars(select(SoundSetting).order_by(SoundSetting.updated_at.desc())).all()


@router.post("", response_model=SoundSettingRead, status_code=201)
def create_setting(payload: SoundSettingCreate, db: Session = Depends(get_db)):
    setting = SoundSetting(**payload.model_dump())
    db.add(setting)
    db.commit()
    db.refresh(setting)
    return setting


@router.get("/{setting_id}", response_model=SoundSettingRead)
def read_setting(setting_id: int, db: Session = Depends(get_db)):
    return get_setting(setting_id, db)


@router.patch("/{setting_id}", response_model=SoundSettingRead)
def update_setting(setting_id: int, payload: SoundSettingUpdate, db: Session = Depends(get_db)):
    setting = get_setting(setting_id, db)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(setting, key, value)
    db.commit()
    db.refresh(setting)
    return setting


@router.delete("/{setting_id}", status_code=204)
def delete_setting(setting_id: int, db: Session = Depends(get_db)):
    db.delete(get_setting(setting_id, db))
    db.commit()

