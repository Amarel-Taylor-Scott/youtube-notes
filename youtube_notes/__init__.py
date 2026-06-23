"""youtube-notes — turn transcripts (or YouTube videos) into Markdown study notes."""

from __future__ import annotations

from .__version__ import __version__
from .notes import Notes, Section, build_notes, format_ts, to_dict, to_markdown
from .transcript import Segment, Transcript, load, parse

__all__ = [
    "__version__",
    "Transcript", "Segment", "load", "parse",
    "build_notes", "to_markdown", "to_dict", "Notes", "Section", "format_ts",
]
