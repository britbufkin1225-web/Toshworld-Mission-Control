from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class AudioFileUpdate(BaseModel):
    display_name: str | None = None
    artist: str | None = None
    album: str | None = None
    title: str | None = None
    genre: str | None = None
    track_number: int | None = None
    year: int | None = None
    bpm: float | None = None
    key_signature: str | None = None
    notes: str | None = None
    is_favorite: bool | None = None
    is_archived: bool | None = None


class AudioFileRead(ORMModel):
    id: int
    original_filename: str
    stored_filename: str
    display_name: str
    file_path: str
    file_extension: str
    mime_type: str | None
    file_size_bytes: int
    duration_seconds: float | None
    bitrate: int | None
    sample_rate: int | None
    channels: int | None
    format: str
    artist: str | None
    album: str | None
    title: str | None
    genre: str | None
    track_number: int | None
    year: int | None
    bpm: float | None
    key_signature: str | None
    date_added: datetime
    date_modified: datetime
    last_played: datetime | None
    notes: str | None
    is_favorite: bool
    is_archived: bool


class PlaylistTrackCreate(BaseModel):
    audio_file_id: int
    transition_note: str | None = None
    cue_point_seconds: float | None = Field(default=None, ge=0)
    volume_adjustment: float = Field(default=0, ge=-60, le=24)
    playback_speed: float = Field(default=1, ge=0.25, le=4)


class PlaylistTrackRead(ORMModel):
    id: int
    position: int
    added_at: datetime
    transition_note: str | None
    cue_point_seconds: float | None
    volume_adjustment: float
    playback_speed: float
    audio_file: AudioFileRead


class PlaylistCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    mood: str | None = None
    genre: str | None = None
    theme: str | None = None
    visibility: str = "private"


class PlaylistUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    mood: str | None = None
    genre: str | None = None
    theme: str | None = None
    visibility: str | None = None
    is_archived: bool | None = None


class PlaylistRead(ORMModel):
    id: int
    name: str
    description: str | None
    mood: str | None
    genre: str | None
    theme: str | None
    visibility: str
    created_at: datetime
    updated_at: datetime
    exported_at: datetime | None
    share_token: str | None
    is_shared: bool
    is_archived: bool
    tracks: list[PlaylistTrackRead] = []


class ReorderItem(BaseModel):
    track_id: int
    position: int = Field(ge=1)


class ReorderRequest(BaseModel):
    tracks: list[ReorderItem]


class FormatOptionCreate(BaseModel):
    target_format: str
    target_bitrate: int | None = None
    target_sample_rate: int | None = None
    normalize_audio: bool = False
    trim_start_seconds: float | None = Field(default=None, ge=0)
    trim_end_seconds: float | None = Field(default=None, ge=0)
    fade_in_seconds: float | None = Field(default=None, ge=0)
    fade_out_seconds: float | None = Field(default=None, ge=0)


class FormatOptionUpdate(FormatOptionCreate):
    target_format: str | None = None
    status: str | None = None


class FormatOptionRead(ORMModel):
    id: int
    audio_file_id: int
    target_format: str
    target_bitrate: int | None
    target_sample_rate: int | None
    normalize_audio: bool
    trim_start_seconds: float | None
    trim_end_seconds: float | None
    fade_in_seconds: float | None
    fade_out_seconds: float | None
    created_at: datetime
    status: str


class CaptureCreate(BaseModel):
    session_name: str
    source_type: str
    input_device: str | None = None
    format: str = "wav"
    sample_rate: int = 44100
    channels: int = 2
    status: str = "planned"
    notes: str | None = None


class CaptureUpdate(BaseModel):
    session_name: str | None = None
    source_type: str | None = None
    input_device: str | None = None
    output_file_path: str | None = None
    format: str | None = None
    duration_seconds: float | None = None
    sample_rate: int | None = None
    channels: int | None = None
    status: str | None = None
    started_at: datetime | None = None
    ended_at: datetime | None = None
    notes: str | None = None


class CaptureRead(ORMModel):
    id: int
    session_name: str
    source_type: str
    input_device: str | None
    output_file_path: str | None
    format: str
    duration_seconds: float | None
    sample_rate: int
    channels: int
    status: str
    started_at: datetime | None
    ended_at: datetime | None
    notes: str | None


class SoundSettingCreate(BaseModel):
    name: str
    bass_boost: float = 0
    treble_boost: float = 0
    gain: float = 0
    compression_enabled: bool = False
    limiter_enabled: bool = False
    reverb_level: float = 0
    echo_level: float = 0
    crossfade_seconds: float = 0
    eq_low: float = 0
    eq_mid: float = 0
    eq_high: float = 0


class SoundSettingUpdate(BaseModel):
    name: str | None = None
    bass_boost: float | None = None
    treble_boost: float | None = None
    gain: float | None = None
    compression_enabled: bool | None = None
    limiter_enabled: bool | None = None
    reverb_level: float | None = None
    echo_level: float | None = None
    crossfade_seconds: float | None = None
    eq_low: float | None = None
    eq_mid: float | None = None
    eq_high: float | None = None


class SoundSettingRead(SoundSettingCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
