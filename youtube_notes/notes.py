"""Turn a Transcript into structured, summarized Markdown study notes.

Pure-stdlib, deterministic extractive summarization: the transcript is split into
timed sections, each section's most salient sentences become bullet points, and a
keyword-frequency pass surfaces topics and global key takeaways. No model or
network is required (but you can post-process the output with an LLM if you like).
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

from .transcript import Segment, Transcript

_STOPWORDS = set("""
a an the and or but if then else for to of in on at by with from into over under
is are was were be been being am do does did doing have has had having will would
shall should can could may might must this that these those it its it's i you he
she we they them his her their our your my me us as so not no yes up down out about
just like get got really very much more most some any all what which who whom whose
than too also only even still well okay ok yeah uh um gonna wanna kind sort thing
things stuff here there where when how why because actually basically literally
""".split())

_SENT = re.compile(r"(?<=[.!?])\s+")
_WORD = re.compile(r"[A-Za-z][A-Za-z'\-]+")


@dataclass
class Section:
    start: float
    title: str
    bullets: list[str] = field(default_factory=list)


@dataclass
class Notes:
    title: str
    source: str
    duration: float
    timed: bool
    topics: list[str] = field(default_factory=list)
    sections: list[Section] = field(default_factory=list)
    takeaways: list[str] = field(default_factory=list)


def format_ts(seconds: float) -> str:
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def _words(text: str) -> list[str]:
    return [w.lower() for w in _WORD.findall(text)]


def _keywords(text: str, n: int) -> list[str]:
    counts = Counter(w for w in _words(text) if w not in _STOPWORDS and len(w) > 2)
    return [w for w, _ in counts.most_common(n)]


def _sentences(text: str) -> list[str]:
    parts = [p.strip() for p in _SENT.split(text) if p.strip()]
    return parts or ([text.strip()] if text.strip() else [])


def _score(sentence: str, kw: Counter, position: int) -> float:
    toks = [w for w in _words(sentence) if w not in _STOPWORDS]
    if not toks:
        return 0.0
    base = sum(kw.get(w, 0) for w in toks) / (len(toks) ** 0.5)
    # gently prefer earlier, non-trivially-short sentences
    length_pen = 0.6 if len(toks) < 4 else 1.0
    pos_bonus = 1.15 if position == 0 else 1.0
    return base * length_pen * pos_bonus


def _grouped_sections(t: Transcript, section_seconds: int) -> list[tuple[float, str]]:
    """Return [(start, text)] sections, by time when available else by word count."""
    if not t.segments:
        return []
    if t.timed:
        buckets: dict[int, list[str]] = {}
        starts: dict[int, float] = {}
        for seg in t.segments:
            key = int(seg.start // section_seconds)
            buckets.setdefault(key, []).append(seg.text.strip())
            starts.setdefault(key, seg.start)
        return [(starts[k], " ".join(buckets[k])) for k in sorted(buckets)]
    # untimed: chunk by ~180 words
    out: list[tuple[float, str]] = []
    words, chunk = 0, []
    for seg in t.segments:
        chunk.append(seg.text.strip())
        words += len(seg.text.split())
        if words >= 180:
            out.append((0.0, " ".join(chunk)))
            words, chunk = 0, []
    if chunk:
        out.append((0.0, " ".join(chunk)))
    return out


def build_notes(t: Transcript, *, section_seconds: int = 300, max_bullets: int = 4) -> Notes:
    full = t.full_text
    kw = Counter(w for w in _words(full) if w not in _STOPWORDS and len(w) > 2)

    sections: list[Section] = []
    for i, (start, text) in enumerate(_grouped_sections(t, section_seconds), 1):
        sents = _sentences(text)
        ranked = sorted(((s, _score(s, kw, j)) for j, s in enumerate(sents)),
                        key=lambda x: x[1], reverse=True)
        bullets = [s for s, sc in ranked[:max_bullets] if sc > 0]
        head = f"Part {i}" if not t.timed else f"[{format_ts(start)}] Part {i}"
        sections.append(Section(start=start, title=head, bullets=bullets))

    # global takeaways = top sentences across the whole transcript
    all_sents = _sentences(full)
    ranked_all = sorted(((s, _score(s, kw, j)) for j, s in enumerate(all_sents)),
                        key=lambda x: x[1], reverse=True)
    takeaways = [s for s, sc in ranked_all[:5] if sc > 0]

    return Notes(
        title=t.title or "Notes",
        source=t.source,
        duration=t.duration,
        timed=t.timed,
        topics=_keywords(full, 8),
        sections=sections,
        takeaways=takeaways,
    )


def to_markdown(notes: Notes) -> str:
    out: list[str] = []
    out.append(f"# {notes.title}\n")
    meta = []
    if notes.source:
        meta.append(f"source: `{notes.source}`")
    if notes.timed and notes.duration:
        meta.append(f"duration: {format_ts(notes.duration)}")
    if meta:
        out.append(" · ".join(meta) + "\n")
    if notes.topics:
        out.append("**Topics:** " + ", ".join(notes.topics) + "\n")

    if notes.takeaways:
        out.append("## Key takeaways\n")
        out.extend(f"- {s}" for s in notes.takeaways)
        out.append("")

    out.append("## Notes\n")
    for sec in notes.sections:
        out.append(f"### {sec.title}\n")
        if sec.bullets:
            out.extend(f"- {b}" for b in sec.bullets)
        else:
            out.append("- _(no salient sentences extracted)_")
        out.append("")

    out.append("---")
    out.append("_Generated by [youtube-notes](https://github.com/Amarel-Taylor-Scott/youtube-notes)._")
    return "\n".join(out)


def to_dict(notes: Notes) -> dict:
    return {
        "title": notes.title,
        "source": notes.source,
        "duration": notes.duration,
        "timed": notes.timed,
        "topics": notes.topics,
        "takeaways": notes.takeaways,
        "sections": [{"start": s.start, "title": s.title, "bullets": s.bullets}
                     for s in notes.sections],
    }
