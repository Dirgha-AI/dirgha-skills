#!/usr/bin/env python3
"""Merge investor target CSVs by normalised firm/person name, with priority.

Standard library only. The first input has the highest priority. Duplicate rows
are merged, conflicts are recorded, and near-duplicates are flagged for human
review rather than merged silently. Nothing is dropped without a count.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

LEGAL_SUFFIXES = {
    "ag",
    "bv",
    "co",
    "company",
    "corp",
    "corporation",
    "gmbh",
    "inc",
    "incorporated",
    "limited",
    "llc",
    "llp",
    "lp",
    "ltd",
    "plc",
    "pty",
    "sa",
    "sarl",
    "sas",
}
PERSON_TITLES = {"dr", "mr", "mrs", "ms", "mx", "prof"}
MERGE_COLUMNS = ("merge_count", "merge_sources", "conflict_fields", "near_duplicate_of")


class InputError(ValueError):
    """Raised when an input file cannot be interpreted."""


def normalise(value: str, drop_tokens: set[str] | None = None) -> str:
    text = unicodedata.normalize("NFKD", value or "")
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("&", " and ")
    text = re.sub(r"[^0-9a-z]+", " ", text.casefold())
    tokens = [token for token in text.split() if token]
    if drop_tokens:
        tokens = [token for token in tokens if token not in drop_tokens]
    return " ".join(tokens)


def firm_key(value: str) -> str:
    return normalise(value, LEGAL_SUFFIXES)


def person_key(value: str) -> str:
    return normalise(value, PERSON_TITLES)


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise InputError(f"{path}: no header row")
        if "firm_name" not in reader.fieldnames:
            raise InputError(f"{path}: missing required column 'firm_name'")
        rows = [dict(row) for row in reader]
    return list(reader.fieldnames), rows


def is_blank(value: str) -> bool:
    return normalise(value, None) in {
        "",
        "unknown",
        "na",
        "n a",
        "tbd",
        "none",
        "null",
        "guess",
        "guessed",
    }


def similarity(left: str, right: str) -> float:
    # CPython's difflib is the maintained, licence-safe matcher; no hand-rolled edit distance.
    return SequenceMatcher(None, left, right).ratio()


def merge_inputs(
    inputs: list[Path],
    near_threshold: float = 0.92,
) -> tuple[list[str], list[dict[str, str]], dict[str, int]]:
    headers: list[str] = []
    loaded: list[tuple[str, list[dict[str, str]]]] = []
    for path in inputs:
        fields, rows = read_csv(path)
        for field in fields:
            if field not in headers:
                headers.append(field)
        loaded.append((path.name, rows))

    merged: dict[tuple, dict[str, str]] = {}
    order: list[tuple] = []
    input_rows = 0
    exact_merges = 0
    unkeyed_rows = 0
    unkeyed_counter = 0

    for label, rows in loaded:
        input_rows += len(rows)
        for row in rows:
            firm = firm_key(row.get("firm_name", ""))
            person = person_key(row.get("person_name", ""))
            if not firm and not person:
                unkeyed_rows += 1
                unkeyed_counter += 1
                key = ("", "", f"row-{unkeyed_counter}")
            elif not firm:
                unkeyed_rows += 1
                unkeyed_counter += 1
                key = ("", person, f"row-{unkeyed_counter}")
            else:
                key = (firm, person)

            if key not in merged:
                record = {field: row.get(field, "") for field in headers}
                record["merge_count"] = "0"
                record["merge_sources"] = label
                record["conflict_fields"] = ""
                record["near_duplicate_of"] = ""
                merged[key] = record
                order.append(key)
                continue

            exact_merges += 1
            record = merged[key]
            record["merge_count"] = str(int(record["merge_count"]) + 1)
            sources = record["merge_sources"].split(";")
            if label not in sources:
                sources.append(label)
            record["merge_sources"] = ";".join(sources)

            conflicts = set(filter(None, record["conflict_fields"].split(";")))
            for field in headers:
                incoming = row.get(field, "")
                current = record.get(field, "")
                if field in MERGE_COLUMNS:
                    continue
                if field in {"firm_name", "person_name"}:
                    continue
                if is_blank(current) and not is_blank(incoming):
                    record[field] = incoming
                    continue
                if is_blank(incoming) or is_blank(current):
                    continue
                if normalise(current, None) != normalise(incoming, None):
                    conflicts.add(field)
            record["conflict_fields"] = ";".join(sorted(conflicts))

    output = [merged[key] for key in order]
    output.sort(key=lambda row: (firm_key(row.get("firm_name", "")), person_key(row.get("person_name", ""))))

    near_duplicates = 0
    if near_threshold > 0 and len(output) > 1:
        keys = [
            (
                firm_key(row.get("firm_name", "")),
                person_key(row.get("person_name", "")),
            )
            for row in output
        ]
        for right in range(1, len(output)):
            right_key = "|".join(keys[right])
            best_score = 0.0
            best_left = None
            for left in range(right):
                left_key = "|".join(keys[left])
                if not left_key or not right_key:
                    continue
                ratio = similarity(left_key, right_key)
                if ratio > best_score:
                    best_score = ratio
                    best_left = left
            if best_left is not None and best_score >= near_threshold:
                near_duplicates += 1
                output[right]["near_duplicate_of"] = "|".join(keys[best_left])

    stats = {
        "input_files": len(inputs),
        "input_rows": input_rows,
        "output_rows": len(output),
        "exact_merges": exact_merges,
        "conflicts": sum(1 for row in output if row["conflict_fields"]),
        "near_duplicates": near_duplicates,
        "unkeyed_rows": unkeyed_rows,
    }
    return headers + list(MERGE_COLUMNS), output, stats


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        action="append",
        required=True,
        help="input CSV; repeat in priority order (first wins)",
    )
    parser.add_argument("--output", required=True, help="merged CSV to write")
    parser.add_argument(
        "--near-threshold",
        type=float,
        default=0.92,
        help="similarity at or above this flags a near-duplicate for review; 0 disables",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not 0 <= args.near_threshold <= 1:
        print("error: --near-threshold must be between 0 and 1", file=sys.stderr)
        return 2
    inputs = [Path(item) for item in args.input]
    try:
        fields, rows, stats = merge_inputs(inputs, args.near_threshold)
        write_csv(Path(args.output), fields, rows)
    except (InputError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(
        "merged: "
        f"input_files={stats['input_files']} "
        f"input_rows={stats['input_rows']} "
        f"output_rows={stats['output_rows']} "
        f"exact_merges={stats['exact_merges']} "
        f"conflicts={stats['conflicts']} "
        f"near_duplicates={stats['near_duplicates']} "
        f"unkeyed_rows={stats['unkeyed_rows']}",
        file=sys.stderr,
    )
    if stats["input_rows"] != stats["output_rows"] + stats["exact_merges"]:
        print(
            "error: row accounting does not balance; inspect the inputs",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
