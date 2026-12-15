"""CLI for net-rss-atom-parser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import parse_feed


def build_parser():
    p = argparse.ArgumentParser(
        prog="net-rss-atom-parser", description="Parse RSS/Atom feeds into normalized entries."
    )
    p.add_argument("feed", nargs="?", default="-", type=Path)
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = sys.stdin.read() if str(args.feed) == "-" else args.feed.read_text(encoding="utf-8")
        report = parse_feed(text)
        report["entries"] = report["entries"][: args.limit]
        if args.format == "json":
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(
                f"{report['kind']}: {report['title']} "
                f"entries={len(report['entries'])} skipped={report['skipped']}"
            )
            for entry in report["entries"]:
                print(f"- {entry['published']} {entry['title']} <{entry['link']}>")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
