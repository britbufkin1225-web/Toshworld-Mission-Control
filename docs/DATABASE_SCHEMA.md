# Database Schema

SQLite is initialized automatically at `data/toshworld.db`. SQLAlchemy owns schema creation.

## Tables

- `audio_files`: stored file identity, filesystem metadata, optional music metadata, and library flags.
- `playlists`: playlist presentation, sharing, archive, and export state.
- `playlist_tracks`: ordered many-to-many association with cue and transition controls.
- `file_format_options`: non-destructive future conversion plans.
- `audio_capture_sessions`: metadata and lifecycle state for planned or completed captures.
- `sound_settings`: reusable sound, dynamics, crossfade, and EQ presets.
- `import_export_history`: audit entries for playlist manifest operations.

## Relationships

```mermaid
erDiagram
  AUDIO_FILES ||--o{ PLAYLIST_TRACKS : included_in
  PLAYLISTS ||--o{ PLAYLIST_TRACKS : contains
  AUDIO_FILES ||--o{ FILE_FORMAT_OPTIONS : plans
  PLAYLISTS ||--o{ IMPORT_EXPORT_HISTORY : records
```

Deleting an audio file cascades its playlist entries and format plans. Deleting a playlist cascades its playlist entries. Export history can retain a nullable playlist reference.

Dates are stored as UTC-style naive SQLite timestamps in the MVP.

