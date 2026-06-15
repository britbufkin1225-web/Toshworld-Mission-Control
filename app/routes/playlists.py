import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.database import EXPORT_DIR, get_db
from app.models import AudioFile, ImportExportHistory, Playlist, PlaylistTrack
from app.schemas import (
    PlaylistCreate,
    PlaylistRead,
    PlaylistTrackCreate,
    PlaylistUpdate,
    ReorderRequest,
)
from app.services.export_service import export_playlist, playlist_payload

router = APIRouter(tags=["playlists"])


def playlist_query():
    return select(Playlist).options(
        selectinload(Playlist.tracks).selectinload(PlaylistTrack.audio_file)
    ).execution_options(populate_existing=True)


def get_playlist(playlist_id: int, db: Session) -> Playlist:
    playlist = db.scalar(playlist_query().where(Playlist.id == playlist_id))
    if not playlist:
        raise HTTPException(404, "Playlist not found")
    return playlist


@router.get("/api/v1/playlists", response_model=list[PlaylistRead])
def list_playlists(archived: bool = False, db: Session = Depends(get_db)):
    return db.scalars(
        playlist_query().where(Playlist.is_archived == archived).order_by(Playlist.updated_at.desc())
    ).all()


@router.get("/api/v1/playlists/{playlist_id}", response_model=PlaylistRead)
def read_playlist(playlist_id: int, db: Session = Depends(get_db)):
    return get_playlist(playlist_id, db)


@router.post("/api/v1/playlists", response_model=PlaylistRead, status_code=201)
def create_playlist(payload: PlaylistCreate, db: Session = Depends(get_db)):
    playlist = Playlist(**payload.model_dump())
    db.add(playlist)
    db.commit()
    return get_playlist(playlist.id, db)


@router.patch("/api/v1/playlists/{playlist_id}", response_model=PlaylistRead)
def update_playlist(playlist_id: int, payload: PlaylistUpdate, db: Session = Depends(get_db)):
    playlist = get_playlist(playlist_id, db)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(playlist, key, value)
    db.commit()
    return get_playlist(playlist_id, db)


@router.delete("/api/v1/playlists/{playlist_id}", status_code=204)
def delete_playlist(playlist_id: int, db: Session = Depends(get_db)):
    playlist = get_playlist(playlist_id, db)
    db.delete(playlist)
    db.commit()


@router.post(
    "/api/v1/playlists/{playlist_id}/tracks",
    response_model=PlaylistRead,
    status_code=201,
)
def add_track(playlist_id: int, payload: PlaylistTrackCreate, db: Session = Depends(get_db)):
    playlist = get_playlist(playlist_id, db)
    audio_file = db.get(AudioFile, payload.audio_file_id)
    if not audio_file:
        raise HTTPException(404, "Audio file not found")
    max_position = db.scalar(
        select(func.max(PlaylistTrack.position)).where(PlaylistTrack.playlist_id == playlist_id)
    ) or 0
    entry = PlaylistTrack(
        playlist_id=playlist.id,
        position=max_position + 1,
        **payload.model_dump(),
    )
    db.add(entry)
    db.commit()
    return get_playlist(playlist_id, db)


@router.delete("/api/v1/playlists/{playlist_id}/tracks/{track_id}", status_code=204)
def remove_track(playlist_id: int, track_id: int, db: Session = Depends(get_db)):
    entry = db.scalar(
        select(PlaylistTrack).where(
            PlaylistTrack.id == track_id, PlaylistTrack.playlist_id == playlist_id
        )
    )
    if not entry:
        raise HTTPException(404, "Playlist track not found")
    db.delete(entry)
    db.commit()
    remaining = db.scalars(
        select(PlaylistTrack)
        .where(PlaylistTrack.playlist_id == playlist_id)
        .order_by(PlaylistTrack.position)
    ).all()
    for index, item in enumerate(remaining, 1):
        item.position = index
    db.commit()


@router.patch("/api/v1/playlists/{playlist_id}/tracks/reorder", response_model=PlaylistRead)
def reorder_tracks(playlist_id: int, payload: ReorderRequest, db: Session = Depends(get_db)):
    playlist = get_playlist(playlist_id, db)
    entries = {entry.id: entry for entry in playlist.tracks}
    if set(entries) != {item.track_id for item in payload.tracks}:
        raise HTTPException(400, "Reorder payload must include every playlist track exactly once")
    positions = [item.position for item in payload.tracks]
    if sorted(positions) != list(range(1, len(positions) + 1)):
        raise HTTPException(400, "Positions must be consecutive and start at 1")
    for item in payload.tracks:
        entries[item.track_id].position = item.position
    db.commit()
    return get_playlist(playlist_id, db)


@router.get("/api/v1/playlists/{playlist_id}/export")
def export_playlist_route(
    playlist_id: int,
    format: str = "json",
    db: Session = Depends(get_db),
):
    playlist = get_playlist(playlist_id, db)
    try:
        output = export_playlist(playlist, format)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    playlist.exported_at = datetime.now(UTC).replace(tzinfo=None)
    db.add(
        ImportExportHistory(
            action_type="export",
            playlist_id=playlist.id,
            file_path=str(output),
            file_format=format,
            status="completed",
            message=f"Exported {len(playlist.tracks)} tracks",
        )
    )
    db.commit()
    media_types = {"json": "application/json", "m3u": "audio/x-mpegurl", "csv": "text/csv"}
    return FileResponse(output, filename=output.name, media_type=media_types[format.lower()])


@router.post("/api/v1/playlists/import", response_model=PlaylistRead, status_code=201)
async def import_playlist(
    playlist_file: UploadFile = File(...),
    name: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    extension = Path(playlist_file.filename or "").suffix.lower()
    content = (await playlist_file.read()).decode("utf-8-sig")
    if extension not in {".json", ".m3u", ".m3u8"}:
        raise HTTPException(415, "Import supports JSON and M3U files")

    if extension == ".json":
        try:
            payload = json.loads(content)
        except json.JSONDecodeError as exc:
            raise HTTPException(400, "Invalid JSON playlist") from exc
        playlist_name = name or payload.get("name") or "Imported Playlist"
        candidates = payload.get("tracks", [])
        filenames = [item.get("filename") for item in candidates if item.get("filename")]
    else:
        playlist_name = name or Path(playlist_file.filename or "Imported Playlist").stem
        filenames = [
            line.strip()
            for line in content.splitlines()
            if line.strip() and not line.startswith("#")
        ]

    playlist = Playlist(name=playlist_name, description="Imported playlist")
    db.add(playlist)
    db.flush()
    matched = 0
    for filename in filenames:
        audio_file = db.scalar(
            select(AudioFile).where(
                (AudioFile.original_filename == Path(filename).name)
                | (AudioFile.stored_filename == Path(filename).name)
            )
        )
        if audio_file:
            matched += 1
            db.add(
                PlaylistTrack(
                    playlist_id=playlist.id,
                    audio_file_id=audio_file.id,
                    position=matched,
                )
            )
    import_path = EXPORT_DIR / f"import-{uuid4().hex[:10]}{extension}"
    import_path.write_text(content, encoding="utf-8")
    db.add(
        ImportExportHistory(
            action_type="import",
            playlist_id=playlist.id,
            file_path=str(import_path),
            file_format=extension.removeprefix("."),
            status="completed",
            message=f"Matched {matched} of {len(filenames)} tracks",
        )
    )
    db.commit()
    return get_playlist(playlist.id, db)


@router.post("/api/v1/playlists/{playlist_id}/share")
def share_playlist(playlist_id: int, db: Session = Depends(get_db)):
    playlist = get_playlist(playlist_id, db)
    playlist.share_token = playlist.share_token or uuid4().hex
    playlist.is_shared = True
    playlist.visibility = "shared"
    db.commit()
    return {"share_token": playlist.share_token, "share_url": f"/api/v1/shared/{playlist.share_token}"}


@router.delete("/api/v1/playlists/{playlist_id}/share", status_code=204)
def unshare_playlist(playlist_id: int, db: Session = Depends(get_db)):
    playlist = get_playlist(playlist_id, db)
    playlist.is_shared = False
    playlist.share_token = None
    playlist.visibility = "private"
    db.commit()


@router.get("/api/v1/shared/{share_token}")
def public_playlist(share_token: str, db: Session = Depends(get_db)):
    playlist = db.scalar(
        playlist_query().where(
            Playlist.share_token == share_token,
            Playlist.is_shared.is_(True),
            Playlist.is_archived.is_(False),
        )
    )
    if not playlist:
        raise HTTPException(404, "Shared playlist not found")
    return playlist_payload(playlist, include_ids=False)
