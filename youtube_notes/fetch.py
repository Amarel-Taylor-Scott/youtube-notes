"""Optional YouTube transcript fetching.

Requires the ``youtube`` extra:

    pip install 'youtube-notes[youtube]'

If the dependency isn't installed, a clear error explains how to proceed (you can
always pass a downloaded ``.srt`` / ``.vtt`` / ``.json`` transcript instead).
"""

from __future__ import annotations

import re

from .transcript import Segment, Transcript

_ID_PATTERNS = [
    re.compile(r"(?:v=|/shorts/|youtu\.be/|/embed/)([A-Za-z0-9_-]{11})"),
    re.compile(r"^([A-Za-z0-9_-]{11})$"),
]


def extract_video_id(url_or_id: str) -> str:
    text = url_or_id.strip()
    for pat in _ID_PATTERNS:
        m = pat.search(text)
        if m:
            return m.group(1)
    raise ValueError(f"Could not extract a YouTube video id from {url_or_id!r}")


def fetch_transcript(url_or_id: str, languages: tuple[str, ...] = ("en",)) -> Transcript:
    video_id = extract_video_id(url_or_id)
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
    except Exception as exc:  # pragma: no cover - requires optional dep
        raise RuntimeError(
            "youtube-transcript-api is not installed. Run: "
            "pip install 'youtube-notes[youtube]'  — or pass a downloaded "
            "transcript file (.srt/.vtt/.json) instead."
        ) from exc
    raw = YouTubeTranscriptApi.get_transcript(video_id, languages=list(languages))  # pragma: no cover
    segments = [Segment(start=float(r["start"]), text=str(r["text"]).strip(),
                        duration=float(r.get("duration", 0.0))) for r in raw]
    return Transcript(segments=[s for s in segments if s.text],
                      title=f"YouTube {video_id}", source=f"https://youtu.be/{video_id}")
