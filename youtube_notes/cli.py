"""youtube-notes CLI — turn a transcript (or a YouTube URL) into Markdown notes."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .__version__ import __version__
from .notes import build_notes, to_dict, to_markdown
from .transcript import Transcript, load


def _emit(notes_obj, as_json: bool, out: str) -> int:
    text = json.dumps(to_dict(notes_obj), indent=2) if as_json else to_markdown(notes_obj)
    if out:
        Path(out).write_text(text + "\n", encoding="utf-8")
        print(f"Wrote {out}")
    else:
        print(text)
    return 0


def cmd_from_file(args: argparse.Namespace) -> int:
    transcript = load(args.path, title=args.title)
    notes_obj = build_notes(transcript, section_seconds=args.section_seconds,
                            max_bullets=args.max_bullets)
    return _emit(notes_obj, args.json, args.out)


def cmd_from_url(args: argparse.Namespace) -> int:
    from .fetch import fetch_transcript
    try:
        transcript = fetch_transcript(args.url, languages=tuple(args.lang))
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if args.title:
        transcript = Transcript(segments=transcript.segments, title=args.title,
                                source=transcript.source)
    notes_obj = build_notes(transcript, section_seconds=args.section_seconds,
                            max_bullets=args.max_bullets)
    return _emit(notes_obj, args.json, args.out)


def cmd_version(_: argparse.Namespace) -> int:
    print(f"youtube-notes {__version__}")
    return 0


def _add_common(p: argparse.ArgumentParser) -> None:
    p.add_argument("--title", default="", help="Override the notes title")
    p.add_argument("--section-seconds", type=int, default=300,
                   help="Section length in seconds (default 300 = 5 min)")
    p.add_argument("--max-bullets", type=int, default=4, help="Max bullets per section")
    p.add_argument("--json", action="store_true", help="Emit structured JSON instead of Markdown")
    p.add_argument("--out", default="", help="Write output to this path")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="youtube-notes",
                                description="Turn a transcript or YouTube video into Markdown notes")
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command")

    pf = sub.add_parser("from-file", help="Build notes from a transcript file (.srt/.vtt/.json/.txt)")
    pf.add_argument("path")
    _add_common(pf)
    pf.set_defaults(func=cmd_from_file)

    pu = sub.add_parser("from-url", help="Fetch a YouTube transcript and build notes (needs [youtube] extra)")
    pu.add_argument("url")
    pu.add_argument("--lang", nargs="+", default=["en"], help="Preferred transcript languages")
    _add_common(pu)
    pu.set_defaults(func=cmd_from_url)

    sub.add_parser("version", help="Print version").set_defaults(func=cmd_version)
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "command", None):
        parser.print_help()
        sys.exit(0)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
