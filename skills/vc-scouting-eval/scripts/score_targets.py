#!/usr/bin/env python3
"""Score and rank an investor target CSV with an explicit, auditable rubric.

Standard library only. Every unknown input contributes zero and is counted as
missing evidence; nothing is imputed. Deterministic ordering makes the output
reproducible for the same input, mandate, weights, and as-of date.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

DIMENSIONS = ("stage", "sector", "geography", "recency", "route", "capacity")
DEFAULT_WEIGHTS = {
    "stage": 20,
    "sector": 25,
    "geography": 15,
    "recency": 20,
    "route": 15,
    "capacity": 10,
}
UNKNOWN_VALUES = {
    "",
    "unknown",
    "n/a",
    "na",
    "tbd",
    "none",
    "null",
    "guess",
    "guessed",
}
SPLIT_RE = re.compile(r"[;,/|]")
MONEY_RE = re.compile(r"^([0-9]+(?:\.[0-9]+)?)\s*([kmb])?$", re.IGNORECASE)


class InputError(ValueError):
    """Raised when the input or the mandate cannot be interpreted."""


def normalise(value: str) -> str:
    """Casefold, strip accents, collapse whitespace and punctuation."""
    text = unicodedata.normalize("NFKD", value or "")
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("&", " and ")
    text = re.sub(r"[^0-9a-z]+", " ", text.casefold())
    return re.sub(r"\s+", " ", text).strip()


def is_unknown(value: str) -> bool:
    return normalise(value) in UNKNOWN_VALUES


def split_values(value: str) -> list[str]:
    if is_unknown(value):
        return []
    parts = (part.strip() for part in SPLIT_RE.split(value))
    return [normalise(part) for part in parts if part.strip()]


def token_match(target_values: list[str], mandate_values: list[str]) -> str:
    """Return 'exact', 'partial', 'none', or 'unknown'."""
    if not target_values or not mandate_values:
        return "unknown"
    for target in target_values:
        for mandate in mandate_values:
            if target == mandate:
                return "exact"
    for target in target_values:
        for mandate in mandate_values:
            shorter, longer = sorted((target, mandate), key=len)
            if len(shorter) >= 3 and shorter in longer:
                return "partial"
    return "none"


def score_stage(target: str, mandate: str) -> tuple[float | None, str]:
    match = token_match(split_values(target), split_values(mandate))
    return {"exact": (1.0, "exact"), "partial": (0.5, "partial"), "none": (0.0, "none")}.get(
        match, (None, "unknown")
    )


def score_sector(target: str, mandate: str) -> tuple[float | None, str]:
    match = token_match(split_values(target), split_values(mandate))
    return {"exact": (1.0, "exact"), "partial": (0.5, "partial"), "none": (0.0, "none")}.get(
        match, (None, "unknown")
    )


def score_geography(target: str, mandate: str) -> tuple[float | None, str]:
    target_values = split_values(target)
    mandate_values = split_values(mandate)
    if not target_values or not mandate_values:
        return None, "unknown"
    for value in target_values:
        if value in {"global", "anywhere", "worldwide"}:
            return 1.0, "global"
    match = token_match(target_values, mandate_values)
    return {"exact": (1.0, "exact"), "partial": (0.5, "partial"), "none": (0.0, "none")}.get(
        match, (None, "unknown")
    )


def parse_date(value: str) -> date | None:
    if is_unknown(value):
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def score_recency(value: str, as_of: date) -> tuple[float | None, str]:
    parsed = parse_date(value)
    if parsed is None:
        return None, "unknown"
    days = (as_of - parsed).days
    if days < 0:
        return 0.0, "future-dated"
    if days <= 183:
        return 1.0, f"{days}d"
    if days <= 365:
        return 0.5, f"{days}d"
    return 0.0, f"{days}d"


def score_route(value: str) -> tuple[float | None, str]:
    if is_unknown(value):
        return None, "unknown"
    text = normalise(value)
    if any(word in text for word in ("closed", "not accepting", "no new")):
        return 0.0, "closed"
    if any(word in text for word in ("intro", "referral", "warm")):
        return 0.5, "indirect"
    return 1.0, "direct"


def parse_money(value: str) -> float | None:
    if is_unknown(value):
        return None
    text = str(value).strip().replace(",", "").replace("_", "").replace(" ", "")
    text = text.replace("$", "").replace("\u20ac", "").replace("\u00a3", "").replace(chr(0x20B9), "")
    match = MONEY_RE.match(text)
    if not match:
        return None
    amount = float(match.group(1))
    suffix = (match.group(2) or "").lower()
    return amount * {"": 1, "k": 1_000, "m": 1_000_000, "b": 1_000_000_000}[suffix]


def score_capacity(
    row_min: str,
    row_max: str,
    mandate_min: str,
    mandate_max: str,
) -> tuple[float | None, str]:
    if is_unknown(mandate_min) and is_unknown(mandate_max):
        return None, "unknown"
    low = parse_money(row_min)
    high = parse_money(row_max)
    want_low = parse_money(mandate_min)
    want_high = parse_money(mandate_max)
    if low is None and high is None:
        return None, "unknown"
    if low is None:
        low = high
    if high is None:
        high = low
    if want_low is None:
        want_low = want_high
    if want_high is None:
        want_high = want_low
    if low is None or high is None or want_low is None or want_high is None:
        return None, "unknown"
    if low > high:
        low, high = high, low
    if want_low > want_high:
        want_low, want_high = want_high, want_low
    if low >= want_low and high <= want_high:
        return 1.0, "inside"
    if max(low, want_low) <= min(high, want_high):
        return 0.5, "overlap"
    return 0.0, "disjoint"


def parse_weights(value: str) -> dict[str, float]:
    if not value:
        return dict(DEFAULT_WEIGHTS)
    weights: dict[str, float] = {}
    for part in value.split(","):
        if not part.strip():
            continue
        if "=" not in part:
            raise InputError(f"weight '{part}' must look like name=value")
        name, raw = (item.strip() for item in part.split("=", 1))
        if name not in DIMENSIONS:
            raise InputError(f"unknown weight dimension '{name}'")
        try:
            weights[name] = float(raw)
        except ValueError as exc:
            raise InputError(f"weight '{name}' is not a number: {raw}") from exc
    missing = [name for name in DIMENSIONS if name not in weights]
    if missing:
        raise InputError("missing weights for: " + ", ".join(missing))
    total = sum(weights.values())
    if total <= 0:
        raise InputError("weights must have a positive total")
    return weights


def mandate_from_args(args: argparse.Namespace) -> dict[str, str]:
    return {
        "stage": args.stage,
        "sector": args.sector,
        "geography": args.geography,
        "cheque_min": args.cheque_min,
        "cheque_max": args.cheque_max,
    }


def score_row(
    row: dict[str, str],
    mandate: dict[str, str],
    weights: dict[str, float],
    as_of: date,
) -> dict[str, str]:
    results: dict[str, tuple[float | None, str]] = {
        "stage": score_stage(row.get("stage_focus", ""), mandate["stage"]),
        "sector": score_sector(row.get("sector_focus", ""), mandate["sector"]),
        "geography": score_geography(row.get("geography", ""), mandate["geography"]),
        "recency": score_recency(row.get("last_activity_date", ""), as_of),
        "route": score_route(row.get("route", "")),
        "capacity": score_capacity(
            row.get("cheque_min", ""),
            row.get("cheque_max", ""),
            mandate["cheque_min"],
            mandate["cheque_max"],
        ),
    }
    total = 0.0
    evidence = 0
    reasons = []
    out = dict(row)
    for dimension in DIMENSIONS:
        value, reason = results[dimension]
        if value is None:
            out[f"{dimension}_score"] = "UNKNOWN"
            reasons.append(f"{dimension}=unknown")
            continue
        evidence += 1
        total += weights[dimension] * value
        out[f"{dimension}_score"] = f"{value:.1f}"
        reasons.append(f"{dimension}={reason}")

    score = round(100.0 * total / sum(weights.values()), 1)
    out["score"] = f"{score:.1f}"
    out["evidence_dimensions"] = str(evidence)
    if score >= 75:
        out["tier"] = "A"
    elif score >= 55:
        out["tier"] = "B"
    elif score >= 35:
        out["tier"] = "C"
    else:
        out["tier"] = "D"

    if evidence == len(DIMENSIONS) and results["recency"][0] == 1.0 and results["route"][0] == 1.0:
        out["confidence"] = "CONFIRMED"
    else:
        out["confidence"] = "PROVISIONAL"
    out["reason_codes"] = "; ".join(reasons)
    return out


def sort_key(row: dict[str, str]) -> tuple:
    return (
        -float(row["score"]),
        -int(row["evidence_dimensions"]),
        normalise(row.get("firm_name", "")),
        normalise(row.get("person_name", "")),
        normalise(row.get("source_url", "")),
    )


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise InputError(f"{path}: no header row")
        if "firm_name" not in reader.fieldnames:
            raise InputError(f"{path}: missing required column 'firm_name'")
        rows = [dict(row) for row in reader]
    return list(reader.fieldnames), rows


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="target CSV to score")
    parser.add_argument("--output", required=True, help="scored CSV to write")
    parser.add_argument("--stage", default="", help="mandate stage, e.g. seed")
    parser.add_argument("--sector", default="", help="mandate sectors, separated by ; or ,")
    parser.add_argument("--geography", default="", help="mandate geographies, separated by ; or ,")
    parser.add_argument("--cheque-min", default="", help="mandate minimum cheque")
    parser.add_argument("--cheque-max", default="", help="mandate maximum cheque")
    parser.add_argument("--as-of", default=date.today().isoformat(), help="recency reference date (YYYY-MM-DD)")
    parser.add_argument(
        "--weights",
        default="",
        help="relative dimension weights, e.g. stage=20,sector=25,... (normalised to 100)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        as_of = parse_date(args.as_of)
        if as_of is None:
            raise InputError(f"--as-of must be YYYY-MM-DD, got '{args.as_of}'")
        weights = parse_weights(args.weights)
        fieldnames, rows = read_csv(Path(args.input))
    except (InputError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    mandate = mandate_from_args(args)
    scored = [score_row(row, mandate, weights, as_of) for row in rows]
    scored.sort(key=sort_key)

    extra = [f"{dimension}_score" for dimension in DIMENSIONS]
    extra += ["score", "evidence_dimensions", "tier", "confidence", "reason_codes"]
    output_fields = fieldnames + [name for name in extra if name not in fieldnames]
    try:
        write_csv(Path(args.output), output_fields, scored)
    except OSError as exc:
        print(f"error: cannot write {args.output}: {exc}", file=sys.stderr)
        return 2

    tiers = {tier: sum(1 for row in scored if row["tier"] == tier) for tier in "ABCD"}
    confirmed = sum(1 for row in scored if row["confidence"] == "CONFIRMED")
    print(
        f"scored {len(scored)} rows as of {as_of.isoformat()}: "
        f"A={tiers['A']} B={tiers['B']} C={tiers['C']} D={tiers['D']}; "
        f"confirmed={confirmed} provisional={len(scored) - confirmed}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
