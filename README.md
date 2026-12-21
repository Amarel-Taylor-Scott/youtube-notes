# 📝 youtube-notes

[![CI](https://github.com/Amarel-Taylor-Scott/youtube-notes/actions/workflows/ci.yml/badge.svg)](https://github.com/Amarel-Taylor-Scott/youtube-notes/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Turn a transcript — or a YouTube video — into clean, sectioned, summarized
Markdown notes.**

Feed it a `.srt`, `.vtt`, `.json`, or plain-text transcript (or a YouTube URL with
the optional extra) and get back tidy study notes: a topics line, key takeaways,
and timestamped sections with the most salient sentences pulled out as bullets.

The summarization is **deterministic and pure-stdlib** (extractive, keyword-based)
— no API key, no model, no network. The YouTube fetch is an optional extra.

## Install

```bash
pip install -e .                    # core (stdlib only)
pip install -e '.[youtube]'         # add YouTube transcript fetching
```

## Quick start

```bash
# From any transcript file (format auto-detected):
youtube-notes from-file lecture.srt --title "Lecture 3" --out notes.md

# Tune section length / detail:
youtube-notes from-file talk.vtt --section-seconds 600 --max-bullets 6

# Structured JSON instead of Markdown:
youtube-notes from-file talk.json --json --out notes.json

# Straight from YouTube (needs the [youtube] extra):
youtube-notes from-url "https://youtu.be/dQw4w9WgXcQ" --lang en --out notes.md
```

Example (`youtube-notes from-file examples/sample.srt --title "Vector DBs 101"`):

```markdown
# Vector DBs 101
source: `examples/sample.srt` · duration: 10:11

**Topics:** vector, search, tutorial, databases, semantic, embeddings

## Key takeaways
- A vector database stores embeddings so you can find items by meaning, not keywords.
- You usually combine dense vector search with a lexical BM25 filter for the best recall.

## Notes
### [0:00] Part 1
- Welcome to this tutorial on vector databases and how they power semantic search.
### [5:01] Part 2
- Indexing strategies like HNSW trade a little accuracy for a huge speedup at scale.
```

## Supported inputs

| Format | Detected by | Notes |
|--------|-------------|-------|
| SubRip `.srt` | extension / `-->` | timestamps preserved |
| WebVTT `.vtt` | extension / `WEBVTT` | header & `NOTE`/`STYLE` skipped |
| JSON `.json` | extension / `[`/`{` | `youtube-transcript-api` shape: `[{start,duration,text}]` |
| Plain text `.txt` | extension / fallback | chunked by word count (no timestamps) |

## Use it as a library

```python
from youtube_notes import load, build_notes, to_markdown

transcript = load("lecture.srt", title="Lecture 3")
notes = build_notes(transcript, section_seconds=300, max_bullets=4)
print(to_markdown(notes))
```

`build_notes` returns a structured `Notes` object (topics, sections, takeaways)
you can post-process — e.g. hand the bullets to an LLM for polishing.

## How summarization works

1. Parse the transcript into timed segments.
2. Split into sections by time window (or by word count if untimed).
3. Score each sentence by keyword frequency (stopword-filtered), length, and
   position; keep the top bullets per section.
4. Extract global key takeaways the same way, plus a topics line.

## Analog 0-100 Calibration and Multi-Silo Org Brain Integration

- **Continuous calibration**: Pair `youtube-notes`'s deterministic extractive takeaways with continuous `0-100` analog confidence calibration (`70%` default usable confidence floor) when distilling video transcripts into durable team knowledge.
- **Agent discovery files**: Machine-readable agent metadata lives in [SKILL.md](SKILL.md), [llms.txt](llms.txt), and [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md).
- **Multi-Silo Org Brain**: Ingest timestamped talk and tutorial notes alongside code and docs using [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator) (`v0.8.0`), or try the free Multi-Silo Org Brain and 0-100 Org Grader at [teleionlabs.com](https://teleionlabs.com/) and [app.teleionlabs.com/grader](https://app.teleionlabs.com/grader).

## License

[MIT](LICENSE) © Amarel Taylor Scott.
