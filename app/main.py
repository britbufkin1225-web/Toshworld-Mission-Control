from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import ROOT_DIR, get_db, initialize_database
from app.models import AudioCaptureSession, AudioFile, ImportExportHistory, Playlist, SoundSetting
from app.routes import audio_capture, files, format_options, playlists, settings


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="Toshworld Mission Control",
    version="1.0.0",
    description="Local-first music library and playlist command center.",
    lifespan=lifespan,
)

app.include_router(files.router)
app.include_router(playlists.router)
app.include_router(format_options.router)
app.include_router(audio_capture.router)
app.include_router(settings.router)
app.mount("/static", StaticFiles(directory=ROOT_DIR / "app" / "static"), name="static")


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(ROOT_DIR / "app" / "static" / "index.html")


@app.get("/health")
def health():
    return {"status": "online", "service": "toshworld-mission-control"}


@app.get("/api/v1/info")
def app_info(db: Session = Depends(get_db)):
    files_count = db.scalar(select(func.count(AudioFile.id))) or 0
    playlists_count = db.scalar(
        select(func.count(Playlist.id)).where(Playlist.is_archived.is_(False))
    ) or 0
    storage_used = db.scalar(select(func.sum(AudioFile.file_size_bytes))) or 0
    return {
        "name": "Toshworld-Mission-Control",
        "version": "1.0.0",
        "status": "online",
        "capabilities": [
            "audio file management",
            "playlist workflows",
            "playlist import/export and sharing",
            "capture session planning",
            "sound preset management",
        ],
        "stats": {
            "total_files": files_count,
            "total_playlists": playlists_count,
            "storage_used_bytes": storage_used,
        },
    }


@app.get("/api/v1/activity")
def activity(db: Session = Depends(get_db)):
    events = []
    for item in db.scalars(select(AudioFile).order_by(AudioFile.date_added.desc()).limit(5)):
        events.append(
            {
                "type": "upload",
                "message": f"Audio registered: {item.display_name}",
                "timestamp": item.date_added,
            }
        )
    for item in db.scalars(
        select(ImportExportHistory).order_by(ImportExportHistory.created_at.desc()).limit(8)
    ):
        events.append(
            {
                "type": item.action_type,
                "message": item.message or f"Playlist {item.action_type}",
                "timestamp": item.created_at,
            }
        )
    for model, label in (
        (AudioCaptureSession, "Capture session planned"),
        (SoundSetting, "Sound preset saved"),
    ):
        date_column = model.id
        for item in db.scalars(select(model).order_by(date_column.desc()).limit(3)):
            timestamp = getattr(item, "created_at", None)
            events.append(
                {
                    "type": "system",
                    "message": f"{label}: {getattr(item, 'session_name', getattr(item, 'name', ''))}",
                    "timestamp": timestamp,
                }
            )
    return sorted(events, key=lambda event: str(event["timestamp"] or ""), reverse=True)[:12]

