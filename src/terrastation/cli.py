"""Command line entry point for offline recovery phrase scanning."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional, Sequence

from .recovery import scan_phrases, validate_phrase


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="terra-station-seed",
        description="Validate Terra Station recovery phrases and scan wallet backup files offline.",
    )
    parser.add_argument(
        "--phrase",
        action="append",
        default=[],
        help="recovery phrase to validate; may be repeated",
    )
    parser.add_argument(
        "--input",
        dest="input_path",
        default=None,
        help="path to a text file with one phrase per line",
    )
    parser.add_argument(
        "--wordlist",
        dest="wordlist_path",
        default=None,
        help="path to a BIP39 wordlist for full membership and checksum checks",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit the scan report as JSON",
    )
    return parser


def load_lines(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def load_wordlist(path: Optional[str]) -> Optional[List[str]]:
    if path is None:
        return None
    return [word.strip() for word in load_lines(path) if word.strip()]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    phrases: List[str] = list(args.phrase)
    if args.input_path:
        phrases.extend(load_lines(args.input_path))

    if not phrases:
        parser.error("provide --phrase or --input with at least one candidate")

    wordlist = load_wordlist(args.wordlist_path)
    report = scan_phrases(phrases, wordlist=wordlist)

    if args.json:
        print(json.dumps(report.as_dict(), indent=2, sort_keys=True))
    else:
        print("scanned=%d valid=%d invalid=%d" % (report.total, report.valid, report.invalid))
        for candidate in report.candidates:
            status = "ok" if candidate.valid else "fail"
            detail = ", ".join(candidate.issues) if candidate.issues else "checksum accepted"
            print("%s %s words=%d fingerprint=%s (%s)" % (
                status,
                candidate.phrase,
                candidate.word_count,
                candidate.fingerprint,
                detail,
            ))
    return 0 if report.valid else 1


if __name__ == "__main__":
    sys.exit(main())
