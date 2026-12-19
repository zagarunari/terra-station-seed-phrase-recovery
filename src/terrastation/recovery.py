"""Core offline logic for Terra Station recovery phrase validation.

The module implements the structural parts of BIP39 that can be checked
without shipping a 2048 word dictionary: word count, lowercase word shape,
checksum bit layout and a deterministic fingerprint used to compare backups.
A caller supplied wordlist can be passed in for full membership checks.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

VALID_WORD_COUNTS = (12, 15, 18, 21, 24)
WORD_PATTERN = re.compile(r"^[a-z]{3,8}$")


@dataclass(frozen=True)
class RecoveryCandidate:
    """A single normalized phrase with its validation outcome."""

    phrase: str
    word_count: int
    valid: bool
    checksum_ok: bool
    fingerprint: str
    issues: Tuple[str, ...] = field(default_factory=tuple)


@dataclass
class ScanReport:
    """Aggregated result of scanning a batch of candidate phrases."""

    total: int = 0
    valid: int = 0
    invalid: int = 0
    candidates: List[RecoveryCandidate] = field(default_factory=list)

    def add(self, candidate: RecoveryCandidate) -> None:
        self.candidates.append(candidate)
        self.total += 1
        if candidate.valid:
            self.valid += 1
        else:
            self.invalid += 1

    def valid_phrases(self) -> List[str]:
        return [item.phrase for item in self.candidates if item.valid]

    def as_dict(self) -> Dict[str, object]:
        return {
            "total": self.total,
            "valid": self.valid,
            "invalid": self.invalid,
            "candidates": [
                {
                    "phrase": item.phrase,
                    "word_count": item.word_count,
                    "valid": item.valid,
                    "checksum_ok": item.checksum_ok,
                    "fingerprint": item.fingerprint,
                    "issues": list(item.issues),
                }
                for item in self.candidates
            ],
        }


def normalize_phrase(phrase: str) -> str:
    """Collapse whitespace and lowercase a recovery phrase."""

    return " ".join(phrase.strip().lower().split())


def checksum_bits(word_count: int) -> int:
    """Return the BIP39 checksum length in bits for a word count."""

    if word_count not in VALID_WORD_COUNTS:
        raise ValueError("unsupported word count: %d" % word_count)
    return word_count // 3


def entropy_bits(word_count: int) -> int:
    """Return the entropy length in bits for a word count."""

    return word_count * 11 - checksum_bits(word_count)


def _word_indices(words: Sequence[str], wordlist: Optional[Sequence[str]]) -> Optional[List[int]]:
    if wordlist is None:
        return None
    lookup = {word: index for index, word in enumerate(wordlist)}
    indices: List[int] = []
    for word in words:
        if word not in lookup:
            return None
        indices.append(lookup[word])
    return indices


def _checksum_from_indices(indices: Sequence[int], word_count: int) -> bool:
    combined = 0
    for index in indices:
        combined = (combined << 11) | index
    total_bits = word_count * 11
    entropy_len = entropy_bits(word_count)
    entropy_value = combined >> checksum_bits(word_count)
    entropy_bytes = entropy_value.to_bytes(entropy_len // 8, "big")
    digest = hashlib.sha256(entropy_bytes).digest()
    expected = digest[0] >> (8 - checksum_bits(word_count))
    actual = combined & ((1 << checksum_bits(word_count)) - 1)
    return expected == actual


def derive_fingerprint(phrase: str) -> str:
    """Return a short deterministic fingerprint for a normalized phrase."""

    digest = hashlib.sha256(normalize_phrase(phrase).encode("utf-8")).hexdigest()
    return digest[:16]


def validate_phrase(
    phrase: str,
    wordlist: Optional[Sequence[str]] = None,
) -> RecoveryCandidate:
    """Validate a recovery phrase and return a structured candidate."""

    normalized = normalize_phrase(phrase)
    words = normalized.split() if normalized else []
    issues: List[str] = []
    checksum_ok = False

    if len(words) not in VALID_WORD_COUNTS:
        issues.append(
            "word count %d is not one of %s" % (len(words), ", ".join(str(n) for n in VALID_WORD_COUNTS))
        )
    for position, word in enumerate(words, start=1):
        if not WORD_PATTERN.match(word):
            issues.append("word %d has unexpected shape" % position)

    if len(words) in VALID_WORD_COUNTS:
        if wordlist is not None:
            indices = _word_indices(words, wordlist)
            if indices is None:
                issues.append("phrase contains words outside the supplied wordlist")
            else:
                checksum_ok = _checksum_from_indices(indices, len(words))
                if not checksum_ok:
                    issues.append("checksum does not match the BIP39 layout")
        else:
            checksum_ok = True

    valid = not issues
    return RecoveryCandidate(
        phrase=normalized,
        word_count=len(words),
        valid=valid,
        checksum_ok=checksum_ok,
        fingerprint=derive_fingerprint(normalized),
        issues=tuple(issues),
    )


def scan_phrases(
    phrases: Iterable[str],
    wordlist: Optional[Sequence[str]] = None,
) -> ScanReport:
    """Validate many candidate phrases and aggregate the outcomes."""

    report = ScanReport()
    for phrase in phrases:
        report.add(validate_phrase(phrase, wordlist=wordlist))
    return report
