"""BountyBoard CLI.

Usage:
  python -m bountyboard build [--targets targets.json]
                              [--out board/board.html]
                              [--index board/board.json]

Reads the same watchlist as BountyWatch, fetches every program page,
extracts key facts, marks change status from the shared snapshot store,
and writes one self-contained HTML board + a JSON index.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .board import build_board
from .render import board_index, render_board_html

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TARGETS = ROOT / "targets.json"
DEFAULT_OUT = ROOT / "board" / "board.html"
DEFAULT_INDEX = ROOT / "board" / "board.json"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def cmd_build(args: argparse.Namespace) -> int:
    targets_path = Path(args.targets)
    if not targets_path.exists():
        print(f"Watchlist not found: {targets_path}")
        return 1
    targets = json.loads(targets_path.read_text(encoding="utf-8"))
    if not targets:
        print("Watchlist is empty.")
        return 1

    generated_at = _now()
    entries = build_board(targets, generated_at)
    for entry in entries:
        detail = entry.status
        if entry.categories:
            detail += f" ({', '.join(entry.categories)})"
        if entry.error:
            detail += f" — {entry.error}"
        print(f"- {entry.name}: {detail}")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_board_html(entries, generated_at), encoding="utf-8")
    index_path = Path(args.index)
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(board_index(entries, generated_at), indent=2),
                          encoding="utf-8")
    print(f"Board written to {out_path}")
    print(f"Index written to {index_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bountyboard", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="Build the HTML board + JSON index")
    p_build.add_argument("--targets", default=str(DEFAULT_TARGETS),
                         help="watchlist JSON (default: repo targets.json)")
    p_build.add_argument("--out", default=str(DEFAULT_OUT),
                         help="HTML output path (default: board/board.html)")
    p_build.add_argument("--index", default=str(DEFAULT_INDEX),
                         help="JSON index path (default: board/board.json)")
    p_build.set_defaults(func=cmd_build)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
