import io

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client(tmp_path):
    engine = create_engine(
        f"sqlite:///{(tmp_path / 'test.db').as_posix()}",
        connect_args={"check_same_thread": False},
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)

    def override_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


def test_health_and_info(client):
    assert client.get("/health").json()["status"] == "online"
    info = client.get("/api/v1/info")
    assert info.status_code == 200
    assert info.json()["name"] == "Toshworld-Mission-Control"


def test_upload_playlist_and_share(client):
    upload = client.post(
        "/api/v1/files/upload",
        files={"audio": ("test-signal.mp3", io.BytesIO(b"ID3-test-audio"), "audio/mpeg")},
    )
    assert upload.status_code == 201
    file_id = upload.json()["id"]

    playlist = client.post("/api/v1/playlists", json={"name": "Test Deck"})
    assert playlist.status_code == 201
    playlist_id = playlist.json()["id"]

    added = client.post(
        f"/api/v1/playlists/{playlist_id}/tracks",
        json={"audio_file_id": file_id, "cue_point_seconds": 2.5},
    )
    assert added.status_code == 201
    assert len(added.json()["tracks"]) == 1

    shared = client.post(f"/api/v1/playlists/{playlist_id}/share")
    assert shared.status_code == 200
    public = client.get(f"/api/v1/shared/{shared.json()['share_token']}")
    assert public.status_code == 200
    assert "audio_file_id" not in public.json()["tracks"][0]
    assert "file_path" not in public.json()["tracks"][0]

    exported = client.get(f"/api/v1/playlists/{playlist_id}/export?format=json")
    assert exported.status_code == 200
    assert exported.headers["content-type"].startswith("application/json")

    assert client.delete(f"/api/v1/files/{file_id}").status_code == 204


def test_capture_sound_and_format_plans(client):
    upload = client.post(
        "/api/v1/files/upload",
        files={"audio": ("plan.wav", io.BytesIO(b"RIFF-test"), "audio/wav")},
    )
    file_id = upload.json()["id"]
    option = client.post(
        f"/api/v1/files/{file_id}/format-options",
        json={"target_format": "flac", "normalize_audio": True},
    )
    assert option.status_code == 201
    assert option.json()["status"] == "planned"

    capture = client.post(
        "/api/v1/audio-capture/sessions",
        json={"session_name": "Line Check", "source_type": "line-in"},
    )
    assert capture.status_code == 201

    preset = client.post(
        "/api/v1/sound-settings",
        json={"name": "Night Drive", "bass_boost": 4, "limiter_enabled": True},
    )
    assert preset.status_code == 201
    assert preset.json()["bass_boost"] == 4

    assert client.delete(f"/api/v1/files/{file_id}").status_code == 204
