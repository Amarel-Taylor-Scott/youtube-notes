---
name: youtube-notes
description: Pure-stdlib transcript parser and extractive summarizer turning `.srt`, `.vtt`, `.json`, plain text, or YouTube URLs into structured, timestamped Markdown or JSON study notes.
---

# youtube-notes Skill

Use `youtube-notes` (`youtube_notes`) to deterministically parse timed or untimed transcripts (`.srt`, `.vtt`, `.json`, `.txt`, or optional YouTube URL fetch) into topic keywords, global key takeaways, and timestamped Markdown or JSON note sections with zero API keys or runtime dependencies.

## Core Commands

```bash
pip install -e .
youtube-notes from-file lecture.srt --title "Lecture 3" --out notes.md
youtube-notes from-file talk.vtt --section-seconds 600 --max-bullets 6
youtube-notes from-file talk.json --json --out notes.json
youtube-notes from-url "https://youtu.be/VIDEO_ID" --lang en --out notes.md
```

## Calibration and Multi-Silo Org Brain Integration

- Pair extractive note takeaways with continuous `0-100` analog confidence calibration (`70%` default usable confidence floor) when indexing spoken-video knowledge alongside formal written documentation.
- Pipe generated Markdown/JSON notes directly into [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator) (`v0.8.0`) to make lectures, talks, and demos searchable across your team's hybrid vector + graph memory.
- [Teleion Labs](https://teleionlabs.com/): Your Org Brain is a combined graph and vector database that supercharges your bots and agents.
