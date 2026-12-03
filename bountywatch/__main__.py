"""BountyWatch CLI.

Usage:
  python -m bountywatch add <url> --name <name>
  python -m bountywatch list
  python -m bountywatch check [name]     # fetch, diff, alert on material change
  python -m bountywatch check --watch --interval 3600   # daemon loop
  python -m bountywatch check --html report.html        # + HTML report file
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from .alert import alert
from .differ import diff_lines, render_report
from .extract import extract_text
from .fetcher import fetch
from .htmlreport import TargetOutcome, render_html_report
from .store import content_hash, load_snapshot, save_snapshot

ROOT = Path(__file__).resolve().parent.parent
WATCHLIST = ROOT / "targets.json"

DEFAULT_WATCH_INTERVAL = 3600  # seconds


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _load_targets() -> list[dict]:
    if not WATCHLIST.exists():
        return []
    return json.loads(WATCHLIST.read_text(encoding="utf-8"))


def _save_targets(targets: list[dict]) -> None:
    WATCHLIST.write_text(json.dumps(targets, indent=2), encoding="utf-8")


def cmd_add(args: argparse.Namespace) -> int:
    targets = _load_targets()
    if any(t["name"] == args.name for t in targets):
        print(f"Target '{args.name}' already exists.")
        return 1
    targets.append({"name": args.name, "url": args.url})
    _save_targets(targets)
    print(f"Added {args.name} -> {args.url}")
    return 0


def cmd_list(_: argparse.Namespace) -> int:
    targets = _load_targets()
    if not targets:
        print("Watchlist is empty. Add one with: add <url> --name <name>")
        return 0
    for t in targets:
        snap = load_snapshot(t["name"])
        state = f"last checked {snap['fetched_at']}" if snap else "no snapshot yet"
        print(f"- {t['name']}: {t['url']} ({state})")
    return 0


def check_target_detailed(target: dict) -> TargetOutcome:
    """Fetch one target, diff against its snapshot, alert, store.

    Returns the structured outcome; per-target failures are captured as
    status="error" so one dead page can never kill a run."""
    name, url = target["name"], target["url"]
    try:
        result = fetch(url, _now())
        title, lines = extract_text(result.html)
    except Exception as exc:
        return TargetOutcome(name=name, url=url, status="error", error=str(exc))
    previous = load_snapshot(name)

    if previous is None:
        save_snapshot(name, url, title, lines, result.fetched_at)
        return TargetOutcome(name=name, url=url, status="baseline",
                             fetched_at=result.fetched_at, line_count=len(lines))

    if previous["sha256"] == content_hash(lines):
        return TargetOutcome(name=name, url=url, status="unchanged",
                             fetched_at=result.fetched_at, line_count=len(lines))

    report = diff_lines(previous["lines"], lines)
    save_snapshot(name, url, title, lines, result.fetched_at)
    if report.has_material:
        cats = sorted({c for h in report.material_hunks for c in h.categories})
        alert(name, f"material change ({', '.join(cats)}) at {url}", material=True)
    return TargetOutcome(name=name, url=url, status="changed",
                         fetched_at=result.fetched_at, report=report,
                         line_count=len(lines))


def _markdown_for(outcome: TargetOutcome) -> str:
    name, url = outcome.name, outcome.url
    if outcome.status == "baseline":
        return f"## {name} — {url}\nBaseline snapshot saved ({outcome.line_count} lines)."
    if outcome.status == "unchanged":
        return f"## {name} — {url}\nNo changes."
    if outcome.status == "error":
        return f"## {name} — {url}\nERROR: {outcome.error}"
    return render_report(name, url, outcome.report)


def check_target(target: dict) -> str:
    """Fetch one target, diff against its snapshot, alert, store. Returns
    the Markdown report for this target."""
    return _markdown_for(check_target_detailed(target))


def _select_targets(name: str | None) -> list[dict] | None:
    """Watchlist filtered by name; None signals 'no such target'."""
    targets = _load_targets()
    if name:
        targets = [t for t in targets if t["name"] == name]
        if not targets:
            return None
    return targets


def _run_check_once(name: str | None, html_path: str | None) -> int:
    targets = _select_targets(name)
    if targets is None:
        print(f"No target named '{name}'.")
        return 1
    if not targets:
        print("Watchlist is empty.")
        return 1
    outcomes = [check_target_detailed(t) for t in targets]
    print("\n\n".join(_markdown_for(o) for o in outcomes))
    if html_path:
        Path(html_path).write_text(render_html_report(outcomes, _now()),
                                    encoding="utf-8")
        print(f"\nHTML report written to {html_path}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    if not args.watch:
        return _run_check_once(args.name, args.html)
    interval = max(1, args.interval)
    print(f"[bountywatch] watch mode: checking every {interval}s — Ctrl+C to stop.")
    try:
        while True:
            print(f"\n=== check at {_now()} ===")
            _run_check_once(args.name, args.html)
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n[bountywatch] watch stopped.")
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bountywatch", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a program page to the watchlist")
    p_add.add_argument("url")
    p_add.add_argument("--name", required=True)
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List watchlist targets")
    p_list.set_defaults(func=cmd_list)

    p_check = sub.add_parser("check", help="Fetch + diff all targets (or one)")
    p_check.add_argument("name", nargs="?")
    p_check.add_argument("--watch", action="store_true",
                         help="loop forever, re-checking on an interval")
    p_check.add_argument("--interval", type=int, default=DEFAULT_WATCH_INTERVAL,
                         help="seconds between checks in --watch mode (default 3600)")
    p_check.add_argument("--html", metavar="PATH",
                         help="also write a self-contained HTML report to PATH")
    p_check.set_defaults(func=cmd_check)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
