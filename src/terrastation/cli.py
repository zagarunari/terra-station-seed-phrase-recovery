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
