from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class AudioFile(Base):
    __tablename__ = "audio_files"

    id: Mapped[int] = mapped_column(primary_key=True)
    original_filename: Mapped[str] = mapped_column(String(255))
    stored_filename: Mapped[str] = mapped_column(String(255), unique=True)
    display_name: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(500))
    file_extension: Mapped[str] = mapped_column(String(20))
    mime_type: Mapped[str | None] = mapped_column(String(120))
    file_size_bytes: Mapped[int] = mapped_column(Integer)
    duration_seconds: Mapped[float | None] = mapped_column(Float)
    bitrate: Mapped[int | None] = mapped_column(Integer)
    sample_rate: Mapped[int | None] = mapped_column(Integer)
    channels: Mapped[int | None] = mapped_column(Integer)
    format: Mapped[str] = mapped_column(String(20))
    artist: Mapped[str | None] = mapped_column(String(255))
    album: Mapped[str | None] = mapped_column(String(255))
    title: Mapped[str | None] = mapped_column(String(255))
    genre: Mapped[str | None] = mapped_column(String(120))
    track_number: Mapped[int | None] = mapped_column(Integer)
    year: Mapped[int | None] = mapped_column(Integer)
    bpm: Mapped[float | None] = mapped_column(Float)
    key_signature: Mapped[str | None] = mapped_column(String(30))
    date_added: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    date_modified: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    last_played: Mapped[datetime | None] = mapped_column(DateTime)
    notes: Mapped[str | None] = mapped_column(Text)
    is_favorite: Mapped[bool] = mapped_column(Boolean, default=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False)

    playlist_entries: Mapped[list["PlaylistTrack"]] = relationship(
        back_populates="audio_file", cascade="all, delete-orphan"
    )
    format_options: Mapped[list["FileFormatOption"]] = relationship(
        back_populates="audio_file", cascade="all, delete-orphan"
    )


class Playlist(Base):
    __tablename__ = "playlists"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    mood: Mapped[str | None] = mapped_column(String(120))
    genre: Mapped[str | None] = mapped_column(String(120))
    theme: Mapped[str | None] = mapped_column(String(120))
    visibility: Mapped[str] = mapped_column(String(30), default="private")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    exported_at: Mapped[datetime | None] = mapped_column(DateTime)
    share_token: Mapped[str | None] = mapped_column(String(120), unique=True)
    is_shared: Mapped[bool] = mapped_column(Boolean, default=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False)

    tracks: Mapped[list["PlaylistTrack"]] = relationship(
        back_populates="playlist",
        cascade="all, delete-orphan",
        order_by="PlaylistTrack.position",
    )


class PlaylistTrack(Base):
    __tablename__ = "playlist_tracks"

    id: Mapped[int] = mapped_column(primary_key=True)
    playlist_id: Mapped[int] = mapped_column(ForeignKey("playlists.id"))
    audio_file_id: Mapped[int] = mapped_column(ForeignKey("audio_files.id"))
    position: Mapped[int] = mapped_column(Integer)
    added_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    transition_note: Mapped[str | None] = mapped_column(Text)
    cue_point_seconds: Mapped[float | None] = mapped_column(Float)
    volume_adjustment: Mapped[float] = mapped_column(Float, default=0)
    playback_speed: Mapped[float] = mapped_column(Float, default=1)

    playlist: Mapped[Playlist] = relationship(back_populates="tracks")
    audio_file: Mapped[AudioFile] = relationship(back_populates="playlist_entries")


class FileFormatOption(Base):
    __tablename__ = "file_format_options"

    id: Mapped[int] = mapped_column(primary_key=True)
    audio_file_id: Mapped[int] = mapped_column(ForeignKey("audio_files.id"))
    target_format: Mapped[str] = mapped_column(String(20))
    target_bitrate: Mapped[int | None] = mapped_column(Integer)
    target_sample_rate: Mapped[int | None] = mapped_column(Integer)
    normalize_audio: Mapped[bool] = mapped_column(Boolean, default=False)
    trim_start_seconds: Mapped[float | None] = mapped_column(Float)
    trim_end_seconds: Mapped[float | None] = mapped_column(Float)
    fade_in_seconds: Mapped[float | None] = mapped_column(Float)
    fade_out_seconds: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    status: Mapped[str] = mapped_column(String(30), default="planned")

    audio_file: Mapped[AudioFile] = relationship(back_populates="format_options")


class AudioCaptureSession(Base):
    __tablename__ = "audio_capture_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    session_name: Mapped[str] = mapped_column(String(255))
    source_type: Mapped[str] = mapped_column(String(80))
    input_device: Mapped[str | None] = mapped_column(String(255))
    output_file_path: Mapped[str | None] = mapped_column(String(500))
    format: Mapped[str] = mapped_column(String(20), default="wav")
    duration_seconds: Mapped[float | None] = mapped_column(Float)
    sample_rate: Mapped[int] = mapped_column(Integer, default=44100)
    channels: Mapped[int] = mapped_column(Integer, default=2)
    status: Mapped[str] = mapped_column(String(30), default="planned")
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime)
    notes: Mapped[str | None] = mapped_column(Text)


class SoundSetting(Base):
    __tablename__ = "sound_settings"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    bass_boost: Mapped[float] = mapped_column(Float, default=0)
    treble_boost: Mapped[float] = mapped_column(Float, default=0)
    gain: Mapped[float] = mapped_column(Float, default=0)
    compression_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    limiter_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    reverb_level: Mapped[float] = mapped_column(Float, default=0)
    echo_level: Mapped[float] = mapped_column(Float, default=0)
    crossfade_seconds: Mapped[float] = mapped_column(Float, default=0)
    eq_low: Mapped[float] = mapped_column(Float, default=0)
    eq_mid: Mapped[float] = mapped_column(Float, default=0)
    eq_high: Mapped[float] = mapped_column(Float, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)


class ImportExportHistory(Base):
    __tablename__ = "import_export_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    action_type: Mapped[str] = mapped_column(String(20))
    playlist_id: Mapped[int | None] = mapped_column(ForeignKey("playlists.id"))
    file_path: Mapped[str | None] = mapped_column(String(500))
    file_format: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(30))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    message: Mapped[str | None] = mapped_column(Text)
