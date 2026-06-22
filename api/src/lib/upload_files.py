"""Utilities for local uploads insted of yt"""
import shutil
import uuid
from pathlib import Path
from typing import Optional

from fastapi import UploadFile

from src.lib.youtube_downloader import (
    SONGS_DIR,
    extract_cover,
    extract_mp3_metadata,
)

# Route: src/lib/file_uploader.py
ALLOWED_EXTENSIONS = {".mp3"}
MAX_FILE_SIZE_BYTES = 80 * 1024 * 1024  # 80 MB


def _sanitize_filename(filename: str) -> str:
    """Strips directory parts and keeps just a safe base filename."""
    return Path(filename).name


def _unique_path_for(filename: str) -> Path:
    """
    Builds a destination path inside SONGS_DIR, prefixing with a short uuid
    to avoid overwriting files with the same name.
    """
    safe_name = _sanitize_filename(filename)
    stem = Path(safe_name).stem
    suffix = Path(safe_name).suffix or ".mp3"
    unique_name = f"{stem}_{uuid.uuid4().hex[:8]}{suffix}"
    return SONGS_DIR / unique_name


def save_uploaded_file(upload_file: UploadFile) -> Path:
    """
    Saves an UploadFile (received from the frontend) into SONGS_DIR.
    Returns the path where it was saved.
    Raises ValueError if the extension isn't allowed.
    """
    original_name = upload_file.filename or "uploaded_song.mp3"
    extension = Path(original_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension: {extension}")

    destination = _unique_path_for(original_name)

    with open(destination, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)

    return destination


def process_uploaded_file(upload_file: UploadFile) -> Optional[dict]:
    """
    Saves an uploaded MP3 and extracts its metadata + cover art,
    reusing the same logic used for YouTube downloads.
    Returns a single dict (not a list, since this handles one file at a time).
    """
    try:
        mp3_path = save_uploaded_file(upload_file)
    except ValueError as e:
        print(e)
        return None

    if not mp3_path.exists():
        print(f"Warning: file was not saved correctly at {mp3_path}")
        return None

    base_name = mp3_path.stem

    mp3_metadata = extract_mp3_metadata(mp3_path)
    cover_path = extract_cover(mp3_path, base_name)

    return {
        "file": str(mp3_path),
        "title": mp3_metadata["title"] or mp3_path.stem,
        "duration": mp3_metadata["duration"],
        "author": mp3_metadata["author"],
        "album": mp3_metadata["album"],
        "year": mp3_metadata["year"],
        "genre": mp3_metadata["genre"],
        "cover": cover_path,
    }


def process_uploaded_files(upload_files: list[UploadFile]) -> list[dict]:
    """
    Same as process_uploaded_file but for multiple files at once
    (e.g. the user selects/drags several MP3s in the frontend).
    Always returns a list of dicts; files that fail are skipped with a warning.
    """
    results: list[dict] = []

    for upload_file in upload_files:
        try:
            result = process_uploaded_file(upload_file)
            if result is not None:
                results.append(result)
        except Exception as e:
            print(f"Skipping {upload_file.filename} due to error: {e}")
            continue

    return results
