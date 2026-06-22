from pathlib import Path
from typing import Optional
import yt_dlp
from mutagen.id3 import ID3, APIC
from mutagen.mp3 import MP3

# Route: src/lib/youtube_downloader.py
ACTUAL_DIR = Path(__file__).resolve()
BASE_DIR = ACTUAL_DIR.parent.parent
SONGS_DIR = BASE_DIR / "media" / "songs"
COVERS_DIR = BASE_DIR / "media" / "covers"

SONGS_DIR.mkdir(parents=True, exist_ok=True)
COVERS_DIR.mkdir(parents=True, exist_ok=True)

OPTS = {
    "format": "bestaudio/best",
    "outtmpl": str(SONGS_DIR / "%(title)s.%(ext)s"),
    "postprocessors": [
        {
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        },
        {
            "key": "EmbedThumbnail",
        },
        {
            "key": "FFmpegMetadata",
        },
    ],
    "writethumbnail": True,
    "quiet": False,
    "no_warnings": False,
}


def extract_cover(mp3_path: Path, base_name: str) -> Optional[str]:
    """Extracts the embedded cover art from the MP3 and saves it to COVERS_DIR. Returns the path or None."""
    try:
        audio = ID3(mp3_path)
        for tag in audio.values():
            if isinstance(tag, APIC):
                extension = "png" if "png" in tag.mime else "jpg"
                cover_path = COVERS_DIR / f"{base_name}.{extension}"
                with open(cover_path, "wb") as img:
                    img.write(tag.data)
                return str(cover_path)
        return None
    except Exception as e:
        print(f"Could not extract cover art: {e}")
        return None


def extract_mp3_metadata(mp3_path: Path) -> dict:
    """Reads ID3 tags from the already-downloaded MP3."""
    audio = MP3(mp3_path, ID3=ID3)

    def get_tag(tag_id):
        try:
            return str(audio.tags.get(tag_id).text[0]) if audio.tags and audio.tags.get(tag_id) else None
        except Exception:
            return None

    return {
        "duration": int(audio.info.length),
        "title": get_tag("TIT2"),
        "author": get_tag("TPE1"),
        "album": get_tag("TALB"),
        "year": get_tag("TDRC") or get_tag("TYER"),
        "genre": get_tag("TCON"),
    }


def _extract_year(upload_date: Optional[str]) -> Optional[str]:
    if upload_date and len(upload_date) >= 4:
        return upload_date[:4]
    return None


def _build_result_from_entry(entry: dict, ydl: yt_dlp.YoutubeDL) -> Optional[dict]:
    """Given a single yt-dlp entry (already downloaded), builds its metadata dict."""
    downloaded_filename = ydl.prepare_filename(entry)
    mp3_path = Path(downloaded_filename).with_suffix(".mp3")

    if not mp3_path.exists():
        print(f"Warning: expected file not found at {mp3_path}")
        return None

    base_name = mp3_path.stem

    mp3_metadata = extract_mp3_metadata(mp3_path)
    cover_path = extract_cover(mp3_path, base_name)

    return {
        "file": str(mp3_path),
        "title": mp3_metadata["title"] or entry.get("title"),
        "duration": mp3_metadata["duration"],
        "author": mp3_metadata["author"] or entry.get("artist") or entry.get("uploader"),
        "album": mp3_metadata["album"] or entry.get("album"),
        "year": mp3_metadata["year"] or _extract_year(entry.get("upload_date")),
        "genre": mp3_metadata["genre"],
        "cover": cover_path,
    }


def download(url: str) -> list[dict]:
    """
    Downloads a single song or a full playlist from the given URL.
    Always returns a list of dicts (one per song), even for a single track.
    """
    results: list[dict] = []

    try:
        with yt_dlp.YoutubeDL(OPTS) as ydl:
            info = ydl.extract_info(url, download=True)

        # Playlists come back with an "entries" key; single videos don't.
        entries = info.get("entries") if info.get("entries") is not None else [info]

        with yt_dlp.YoutubeDL(OPTS) as ydl:
            for entry in entries:
                if entry is None:
                    # yt-dlp can yield None for unavailable/private videos in a playlist
                    continue
                try:
                    result = _build_result_from_entry(entry, ydl)
                    if result is not None:
                        results.append(result)
                except Exception as e:
                    print(f"Skipping a track due to error: {e}")
                    continue

        return results

    except yt_dlp.utils.DownloadError as e:
        print(e)
        return results
