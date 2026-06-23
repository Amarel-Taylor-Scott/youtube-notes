# Contributing

Thanks for helping improve **youtube-notes**!

## Dev setup

```bash
pip install -e ".[dev]"      # core + pytest/ruff (no network needed)
pytest -q                    # the suite runs fully offline on bundled fixtures
```

For YouTube fetching: `pip install -e '.[youtube]'`.

## Where things live

- **Transcript parsing** → `youtube_notes/transcript.py` (add a format here).
- **Notes / summarization** → `youtube_notes/notes.py` (scoring, sections, render).
- **YouTube fetch** → `youtube_notes/fetch.py` (optional dependency only).
- Keep the **core dependency-free**; network/optional pieces stay behind extras so
  tests and CI run without a browser or API.

## Quality bar

- Add/extend tests in `tests/` against in-repo fixtures.
- `pytest -q` passes and `python -m compileall youtube_notes` is clean.
