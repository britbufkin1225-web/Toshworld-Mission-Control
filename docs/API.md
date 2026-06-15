# API Reference

Interactive OpenAPI documentation is served at `/docs`.

## System

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Serve the dashboard |
| GET | `/health` | Service health |
| GET | `/api/v1/info` | Capabilities and dashboard totals |
| GET | `/api/v1/activity` | Recent local activity |

## Audio Files

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/v1/files` | List and filter files |
| GET | `/api/v1/files/{file_id}` | Read metadata |
| POST | `/api/v1/files/upload` | Upload allowed audio |
| GET | `/api/v1/files/{file_id}/download` | Download original file |
| PATCH | `/api/v1/files/{file_id}` | Edit metadata and flags |
| DELETE | `/api/v1/files/{file_id}` | Delete database record and local file |

List filters: `search`, `format`, `genre`, `artist`, `favorite`, `archived`, `sort`, and `limit`.

## Playlists

| Method | Route | Purpose |
|---|---|---|
| GET/POST | `/api/v1/playlists` | List or create playlists |
| GET/PATCH/DELETE | `/api/v1/playlists/{playlist_id}` | Manage one playlist |
| POST | `/api/v1/playlists/{playlist_id}/tracks` | Add a track |
| DELETE | `/api/v1/playlists/{playlist_id}/tracks/{track_id}` | Remove a track |
| PATCH | `/api/v1/playlists/{playlist_id}/tracks/reorder` | Set all track positions |
| POST | `/api/v1/playlists/import` | Import JSON or M3U |
| GET | `/api/v1/playlists/{playlist_id}/export?format=json` | Export JSON, M3U, or CSV |
| POST/DELETE | `/api/v1/playlists/{playlist_id}/share` | Enable or revoke sharing |
| GET | `/api/v1/shared/{share_token}` | Read a sanitized public playlist |

## Format Plans

| Method | Route |
|---|---|
| GET/POST | `/api/v1/files/{file_id}/format-options` |
| PATCH/DELETE | `/api/v1/format-options/{option_id}` |

Format options are planning records. The MVP does not execute conversion.

## Capture Sessions

`GET/POST /api/v1/audio-capture/sessions` and `GET/PATCH/DELETE /api/v1/audio-capture/sessions/{session_id}`.

## Sound Presets

`GET/POST /api/v1/sound-settings` and `GET/PATCH/DELETE /api/v1/sound-settings/{setting_id}`.

