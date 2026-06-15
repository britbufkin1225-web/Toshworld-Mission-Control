import csv
import json
from datetime import UTC, datetime
from pathlib import Path

from app.database import EXPORT_DIR
from app.models import Playlist


def playlist_payload(playlist: Playlist, include_ids: bool = True) -> dict:
    tracks = []
    for entry in playlist.tracks:
        item = {
            "position": entry.position,
            "display_name": entry.audio_file.display_name,
            "filename": entry.audio_file.original_filename,
            "format": entry.audio_file.format,
            "artist": entry.audio_file.artist,
            "title": entry.audio_file.title,
            "duration_seconds": entry.audio_file.duration_seconds,
            "cue_point_seconds": entry.cue_point_seconds,
            "transition_note": entry.transition_note,
            "volume_adjustment": entry.volume_adjustment,
            "playback_speed": entry.playback_speed,
        }
        if include_ids:
            item["audio_file_id"] = entry.audio_file.id
        tracks.append(item)
    return {
        "name": playlist.name,
        "description": playlist.description,
        "mood": playlist.mood,
        "genre": playlist.genre,
        "theme": playlist.theme,
        "tracks": tracks,
    }


def export_playlist(playlist: Playlist, file_format: str) -> Path:
    file_format = file_format.lower()
    if file_format not in {"json", "m3u", "csv"}:
        raise ValueError("Export format must be json, m3u, or csv")
    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    safe_name = "".join(c if c.isalnum() or c in "-_" else "-" for c in playlist.name)
    output = EXPORT_DIR / f"{safe_name or 'playlist'}-{stamp}.{file_format}"

    if file_format == "json":
        output.write_text(json.dumps(playlist_payload(playlist), indent=2), encoding="utf-8")
    elif file_format == "m3u":
        lines = ["#EXTM3U"]
        for entry in playlist.tracks:
            duration = int(entry.audio_file.duration_seconds or -1)
            lines.extend(
                [
                    f"#EXTINF:{duration},{entry.audio_file.display_name}",
                    entry.audio_file.original_filename,
                ]
            )
        output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    else:
        with output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["position", "display_name", "artist", "format", "cue_point", "transition"])
            for entry in playlist.tracks:
                writer.writerow(
                    [
                        entry.position,
                        entry.audio_file.display_name,
                        entry.audio_file.artist or "",
                        entry.audio_file.format,
                        entry.cue_point_seconds or "",
                        entry.transition_note or "",
                    ]
                )
    return output
