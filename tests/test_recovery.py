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
    def test_normalize_and_derive_fingerprint_is_stable(self):
        raw = "  Abandon   Ability  ABLE  "
        normalized = normalize_phrase(raw)
        self.assertEqual(normalized, "abandon ability able")
        self.assertEqual(derive_fingerprint(raw), derive_fingerprint(normalized))
        self.assertEqual(len(derive_fingerprint(normalized)), 16)

    def test_validate_phrase_reports_word_count_and_shape_issues(self):
        candidate = validate_phrase("abandon ability able")
        self.assertFalse(candidate.valid)
        self.assertEqual(candidate.word_count, 3)
        self.assertTrue(any("word count" in issue for issue in candidate.issues))

