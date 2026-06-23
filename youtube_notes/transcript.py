"""Transcript model + parsers for SRT, WebVTT, JSON, and plain text.

All parsing is pure-stdlib so notes can be generated from any transcript without
a network call. The JSON shape matches what ``youtube-transcript-api`` returns:
a list of ``{"start": float, "duration": float, "text": str}``.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Segment:
    start: float          # seconds from the start of the video
    text: str
    duration: float = 0.0


@dataclass
class Transcript:
    segments: list[Segment] = field(default_factory=list)
    title: str = ""
    source: str = ""

    @property
    def timed(self) -> bool:
        return any(s.start > 0 for s in self.segments)

    @property
    def duration(self) -> float:
        if not self.segments:
            return 0.0
        last = self.segments[-1]
        return max(s.start for s in self.segments) + (last.duration or 0.0)

    @property
    def full_text(self) -> str:
        return " ".join(s.text.strip() for s in self.segments if s.text.strip())


_TS = re.compile(r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})")


def parse_timestamp(text: str) -> float:
    m = _TS.search(text)
    if not m:
        return 0.0
    hours = int(m.group(1) or 0)
    minutes = int(m.group(2))
    seconds = int(m.group(3))
    millis = int(m.group(4).ljust(3, "0"))
    return hours * 3600 + minutes * 60 + seconds + millis / 1000.0


def _blocks(text: str) -> list[list[str]]:
    blocks: list[list[str]] = []
    current: list[str] = []
    for line in text.splitlines():
        if line.strip() == "":
            if current:
                blocks.append(current)
                current = []
        else:
            current.append(line)
    if current:
        blocks.append(current)
    return blocks


def from_srt(text: str) -> list[Segment]:
    segments: list[Segment] = []
    for block in _blocks(text):
        cue = next((ln for ln in block if "-->" in ln), None)
        if cue is None:
            continue
        idx = block.index(cue)
        body = " ".join(ln.strip() for ln in block[idx + 1:]).strip()
        if not body:
            continue
        left, _, right = cue.partition("-->")
        start = parse_timestamp(left)
        end = parse_timestamp(right)
        segments.append(Segment(start=start, text=body, duration=max(0.0, end - start)))
    return segments


def from_vtt(text: str) -> list[Segment]:
    # Drop the WEBVTT header and NOTE/STYLE blocks, then reuse the SRT logic.
    cleaned = []
    for block in _blocks(text):
        head = block[0].strip().upper()
        if head.startswith("WEBVTT") or head.startswith("NOTE") or head.startswith("STYLE"):
            continue
        cleaned.append("\n".join(block))
    return from_srt("\n\n".join(cleaned))


def from_json(text: str) -> list[Segment]:
    data = json.loads(text)
    items = data["segments"] if isinstance(data, dict) and "segments" in data else data
    segments: list[Segment] = []
    for it in items:
        segments.append(Segment(
            start=float(it.get("start", 0.0)),
            text=str(it.get("text", "")).strip(),
            duration=float(it.get("duration", 0.0)),
        ))
    return [s for s in segments if s.text]


def from_text(text: str) -> list[Segment]:
    # No timing available: one segment per non-empty line.
    return [Segment(start=0.0, text=ln.strip()) for ln in text.splitlines() if ln.strip()]


def _sniff(text: str) -> str:
    head = text.lstrip()[:200].upper()
    if head.startswith("WEBVTT"):
        return "vtt"
    if head[:1] in "[{":
        return "json"
    if "-->" in text[:2000]:
        return "srt"
    return "text"


def parse(text: str, fmt: str = "auto") -> list[Segment]:
    if fmt == "auto":
        fmt = _sniff(text)
    return {"srt": from_srt, "vtt": from_vtt, "json": from_json, "text": from_text}[fmt](text)


def load(path: str | Path, title: str = "") -> Transcript:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    ext = p.suffix.lower().lstrip(".")
    fmt = ext if ext in {"srt", "vtt", "json"} else ("text" if ext in {"txt", "md"} else "auto")
    segments = parse(text, fmt)
    return Transcript(segments=segments, title=title or p.stem, source=str(p))
