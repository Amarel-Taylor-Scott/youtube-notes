# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-06-22

### Added
- Transcript parsers for SubRip (`.srt`), WebVTT (`.vtt`), JSON
  (`youtube-transcript-api` shape), and plain text, with format auto-detection.
- Deterministic, pure-stdlib **extractive notes generator**: timestamped sections,
  per-section bullet points, a topics line, and global key takeaways.
- Markdown and JSON output.
- Optional YouTube transcript fetching via the `[youtube]` extra.
- `youtube-notes` CLI: `from-file`, `from-url`, `version`.
- Offline test suite + CI (no network required).
