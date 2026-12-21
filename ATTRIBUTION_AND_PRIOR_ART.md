# Attribution and Prior Art

`youtube-notes` is an MIT-licensed, pure-stdlib Python library and CLI maintained by Taylor Scott Amarel (`@Amarel-Taylor-Scott`).

## Upstream Formats, Extras, and Prior Art

- **SubRip (`.srt`) and W3C WebVTT (`.vtt`) Subtitle Specifications**: Parsed deterministically using Python standard library primitives with timestamp preservation.
- **`youtube-transcript-api` (optional `[youtube]` extra)**: Optional third-party dependency supporting `from-url` transcript retrieval and matching the `[{start, duration, text}]` JSON transcript schema.
- **Extractive Keyword-Frequency Summarization**: Uses classical stopword-filtered term-frequency, sentence-length, and positional salience scoring (Luhn-style extractive scoring) so summaries remain deterministic, fast, and offline.

## Ecosystem Links

- Local Multi-Silo Org Brain generator (`v0.8.0`): [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)
- Free Teleion Labs Multi-Silo Org Brain and 0-100 Org Grader: [teleionlabs.com](https://teleionlabs.com/) | [app.teleionlabs.com/grader](https://app.teleionlabs.com/grader)

## License

MIT License. See [LICENSE](LICENSE).
