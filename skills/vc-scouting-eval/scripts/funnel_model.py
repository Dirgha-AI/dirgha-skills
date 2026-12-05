#!/usr/bin/env python3
"""Turn user-supplied benchmark ranges into hand-checkable funnel scenarios.

Standard library only. The script does not invent rates: every rate is an
argument, printed back with its label. It models arithmetic, not a forecast and
not a timeline.
"""
from __future__ import annotations

import argparse
import math
import sys


class InputError(ValueError):
    """Raised when a rate or range cannot be interpreted."""


def parse_range(value: str, name: str) -> tuple[float, float]:
    parts = [part.strip() for part in value.split(",") if part.strip()]
    if len(parts) == 1:
        parts = [parts[0], parts[0]]
    if len(parts) != 2:
        raise InputError(f"{name} must be 'low,high' or a single number, got '{value}'")
    try:
        low, high = (float(part) for part in parts)
    except ValueError as exc:
        raise InputError(f"{name} contains a non-number: '{value}'") from exc
    if low < 0 or high < 0 or low > 100 or high > 100:
        raise InputError(f"{name} must be between 0 and 100, got '{value}'")
    if low > high:
        raise InputError(f"{name} low is greater than high: '{value}'")
    return low, high


def midpoint(low: float, high: float) -> float:
    return (low + high) / 2.0


def compute(
    touches: float,
    reply_pct: float,
    meeting_pct: float,
    term_sheet_pct: float,
) -> dict[str, float]:
    replies = touches * reply_pct / 100.0
    meetings = replies * meeting_pct / 100.0
    term_sheets = meetings * term_sheet_pct / 100.0
    return {
        "touches": touches,
        "reply_pct": reply_pct,
        "meeting_pct": meeting_pct,
        "term_sheet_pct": term_sheet_pct,
        "replies": replies,
        "meetings": meetings,
        "term_sheets": term_sheets,
        "touches_per_meeting": (touches / meetings) if meetings else math.inf,
    }


def scenarios(
    touches: float,
    reply_range: tuple[float, float],
    meeting_range: tuple[float, float],
    term_sheet_range: tuple[float, float],
) -> list[tuple[str, dict[str, float]]]:
    low = compute(touches, reply_range[0], meeting_range[0], term_sheet_range[0])
    mid = compute(
        touches,
        midpoint(*reply_range),
        midpoint(*meeting_range),
        midpoint(*term_sheet_range),
    )
    high = compute(touches, reply_range[1], meeting_range[1], term_sheet_range[1])
    return [("low", low), ("mid", mid), ("high", high)]


def fmt(value: float) -> str:
    if math.isinf(value):
        return "UNKNOWN"
    text = f"{value:.4f}".rstrip("0").rstrip(".")
    return text or "0"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--touches", type=float, required=True, help="first-contact sends")
    parser.add_argument(
        "--reply-rate",
        required=True,
        help="replies as a percent of touches, e.g. 0.45,3.43",
    )
    parser.add_argument(
        "--meeting-rate",
        required=True,
        help="first meetings as a percent of replies, e.g. 30,60",
    )
    parser.add_argument(
        "--term-sheet-rate",
        required=True,
        help="term sheets as a percent of first meetings, e.g. 5,15",
    )
    parser.add_argument(
        "--label",
        default="user-supplied",
        help="where the ranges came from (printed in the assumptions)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.touches <= 0:
        print("error: --touches must be greater than zero", file=sys.stderr)
        return 2
    try:
        reply_range = parse_range(args.reply_rate, "--reply-rate")
        meeting_range = parse_range(args.meeting_rate, "--meeting-rate")
        term_sheet_range = parse_range(args.term_sheet_rate, "--term-sheet-rate")
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    rows = scenarios(args.touches, reply_range, meeting_range, term_sheet_range)

    print("Assumptions")
    print(f"  source label: {args.label}")
    print(f"  touches: {fmt(args.touches)} first-contact sends")
    print(f"  reply rate: {fmt(reply_range[0])}% to {fmt(reply_range[1])}% of touches")
    print(f"  meeting rate: {fmt(meeting_range[0])}% to {fmt(meeting_range[1])}% of replies")
    print(
        f"  term-sheet rate: {fmt(term_sheet_range[0])}% to "
        f"{fmt(term_sheet_range[1])}% of first meetings"
    )
    print(
        "  formula: replies = touches x reply%; meetings = replies x meeting%; "
        "term sheets = meetings x term-sheet%"
    )
    print("")
    print("Scenarios")
    header = (
        "  scenario  reply%  meet/reply%  ts/meet%  replies  meetings  term sheets  "
        "touches per meeting"
    )
    print(header)
    for name, row in rows:
        print(
            "  {name:<8}  {reply:>6}  {meeting:>11}  {ts:>8}  {replies:>7}  "
            "{meetings:>8}  {term_sheets:>11}  {tpm:>19}".format(
                name=name,
                reply=fmt(row["reply_pct"]),
                meeting=fmt(row["meeting_pct"]),
                ts=fmt(row["term_sheet_pct"]),
                replies=fmt(row["replies"]),
                meetings=fmt(row["meetings"]),
                term_sheets=fmt(row["term_sheets"]),
                tpm=fmt(row["touches_per_meeting"]),
            )
        )

    print("")
    print("Hand-check")
    for name, row in rows:
        print(
            f"  {name}: {fmt(row['touches'])} x {fmt(row['reply_pct'])}% = "
            f"{fmt(row['replies'])} replies; {fmt(row['replies'])} x "
            f"{fmt(row['meeting_pct'])}% = {fmt(row['meetings'])} meetings; "
            f"{fmt(row['meetings'])} x {fmt(row['term_sheet_pct'])}% = "
            f"{fmt(row['term_sheets'])} term sheets"
        )

    print("")
    print("This is arithmetic, not a forecast. Timeline and meeting sequencing are not modelled.")
    print("Range provenance belongs in the label; see references/funnel-benchmarks.md for public sources.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
