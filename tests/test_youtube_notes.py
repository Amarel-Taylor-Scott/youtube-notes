"""Offline tests — parsing + notes generation, no network needed."""

from __future__ import annotations

import json

from youtube_notes import build_notes, parse, to_dict, to_markdown
from youtube_notes.notes import format_ts
from youtube_notes.transcript import Transcript, from_json, from_srt, from_vtt, parse_timestamp

SRT = """1
00:00:01,000 --> 00:00:04,000
Hello and welcome to the show about rockets.

2
00:00:04,500 --> 00:00:09,000
Rockets work by throwing mass downward very fast.
"""

VTT = """WEBVTT

NOTE this is a note

00:00:01.000 --> 00:00:04.000
Hello and welcome to the show about rockets.

00:00:04.500 --> 00:00:09.000
Rockets work by throwing mass downward very fast.
"""


def test_parse_timestamp():
    assert parse_timestamp("00:01:02,500 -->") == 62.5
    assert parse_timestamp("01:02.250") == 62.25


def test_from_srt():
    segs = from_srt(SRT)
    assert len(segs) == 2
    assert segs[0].start == 1.0
    assert "rockets" in segs[0].text.lower()
    assert segs[0].duration == 3.0


def test_from_vtt_skips_header_and_notes():
    segs = from_vtt(VTT)
    assert len(segs) == 2
    assert segs[1].start == 4.5


def test_from_json_matches_youtube_api_shape():
    raw = json.dumps([{"start": 0.0, "duration": 2.0, "text": "first"},
                      {"start": 2.0, "duration": 2.0, "text": "second"}])
    segs = from_json(raw)
    assert [s.text for s in segs] == ["first", "second"]
    assert segs[1].start == 2.0


def test_parse_autodetect():
    assert len(parse(SRT)) == 2
    assert len(parse(VTT)) == 2


def test_transcript_properties():
    t = Transcript(from_srt(SRT))
    assert t.timed is True
    assert t.duration >= 9.0
    assert "rockets" in t.full_text.lower()


def test_build_notes_timed_sections():
    # 0s and 300s buckets -> two sections
    t = Transcript([
        *from_srt(SRT),
    ])
    t.segments.append(t.segments[-1].__class__(start=305.0, text="Staging separates spent boosters to shed weight."))
    notes = build_notes(t, section_seconds=300, max_bullets=3)
    assert notes.timed is True
    assert len(notes.sections) == 2
    assert notes.sections[1].title.startswith("[5:0")  # ~5:05
    assert notes.topics  # keywords extracted
    md = to_markdown(notes)
    assert md.startswith("# ")
    assert "## Notes" in md
    assert "## Key takeaways" in md


def test_build_notes_untimed_text():
    t = parse("Plain note line one. Plain note line two about vectors and search.\n"
              "Another line about embeddings and ranking.", fmt="text")
    transcript = Transcript(t)
    assert transcript.timed is False
    notes = build_notes(transcript)
    assert len(notes.sections) >= 1
    assert notes.sections[0].title.startswith("Part")  # no timestamp prefix


def test_notes_json_roundtrip():
    transcript = Transcript(from_srt(SRT))
    notes = build_notes(transcript)
    data = json.loads(json.dumps(to_dict(notes)))
    assert "sections" in data and "takeaways" in data


def test_format_ts():
    assert format_ts(65) == "1:05"
    assert format_ts(3725) == "1:02:05"
