import unittest

from terrastation.recovery import (
    checksum_bits,
    derive_fingerprint,
    entropy_bits,
    normalize_phrase,
    scan_phrases,
    validate_phrase,
)

SAMPLE_WORDS = [
    "abandon",
    "ability",
    "able",
    "about",
    "above",
    "absent",
    "absorb",
    "abstract",
    "absurd",
    "abuse",
    "access",
    "accident",
    "account",
    "accuse",
    "achieve",
    "acid",
    "acoustic",
    "acquire",
    "across",
    "act",
    "action",
    "actor",
    "actress",
    "actual",
]


class RecoveryValidationTests(unittest.TestCase):
