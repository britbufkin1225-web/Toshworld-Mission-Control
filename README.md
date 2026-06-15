# Toshworld-Mission-Control

Toshworld-Mission-Control is a local-first music library and playlist management dashboard built to demonstrate backend API design, database modeling, file handling, dashboard UI, playlist workflows, and audio-management architecture.

The project pairs a FastAPI and SQLite backend with a responsive dark-neon control surface inspired by DJ hardware and futuristic audio workstations.

## Features

- Upload, index, search, filter, download, favorite, edit, and delete local audio files
- Create playlists, add or remove tracks, and reorder playlist entries through the API
- Store cue points, transition notes, playback speed, and volume adjustment
- Import JSON and M3U playlists by matching filenames in the local vault
- Export playlists as JSON, M3U, or CSV
- Generate revocable public playlist share links with private paths and IDs removed
- Save planned format conversion settings without modifying source audio
- Track metadata-only audio capture sessions
- Save reusable sound and EQ presets
- View live dashboard telemetry and recent activity

## Stack

- Python 3.11+
- FastAPI and Pydantic
- SQLAlchemy 2 and SQLite
- Plain HTML, CSS, and JavaScript
- Local filesystem storage

## Install

### Windows one-click start

Double-click `START_TOSHWORLD.bat`. On first launch it creates a local Python environment, installs the required packages, selects an available port, and opens the dashboard automatically.

Python 3.11 or newer must be installed. If Python is missing, the launcher displays the official download URL and keeps the error visible.

### Manual installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

```powershell
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`. API documentation is available at `http://127.0.0.1:8000/docs`.

The terminal running Uvicorn must remain open while using the dashboard. If port `8000` is already occupied, use another port:

```powershell
python -m uvicorn app.main:app --reload --port 8017
```

Then open `http://127.0.0.1:8017`.

The application automatically creates `data/toshworld.db` and the upload, export, and recording storage directories.

## API Overview

The API is rooted at `/api/v1`. Major resources include:

- `/files`
- `/playlists`
- `/shared/{share_token}`
- `/audio-capture/sessions`
- `/sound-settings`
- `/format-options/{option_id}`

See [docs/API.md](docs/API.md) for the complete route list.

## Screenshot

Screenshot placeholder: run the dashboard locally and capture the main control surface for the portfolio README.

## Tests

```powershell
python -m pytest
```

## Project Layout

```text
app/        FastAPI app, models, routes, services, and dashboard assets
data/       Local SQLite database
docs/       API, schema, feature, and roadmap documentation
storage/    Uploaded audio, playlist exports, and future recordings
tests/      API integration tests
```

## Portfolio Framing

This MVP intentionally focuses on a realistic backend and local workflow: relational data modeling, multipart file handling, private/public response boundaries, import/export formats, and a polished framework-free UI.

## Roadmap

Future releases can add Mutagen metadata extraction, FFmpeg conversion, browser MediaRecorder capture, waveform previews, true audio playback, authentication, and cloud storage. These are documented in [docs/ROADMAP.md](docs/ROADMAP.md).
