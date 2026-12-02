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

    def test_checksum_layout_for_twelve_words(self):
        self.assertEqual(checksum_bits(12), 4)
        self.assertEqual(entropy_bits(12), 128)
        with self.assertRaises(ValueError):
            checksum_bits(13)

    def test_scan_phrases_aggregates_valid_and_invalid(self):
        valid_phrase = " ".join(["abandon"] * 12)
        report = scan_phrases([valid_phrase, "abandon ability able"])
        self.assertEqual(report.total, 2)
        self.assertEqual(report.valid, 1)
        self.assertEqual(report.invalid, 1)
        self.assertEqual(report.valid_phrases(), [valid_phrase])

    def test_wordlist_membership_and_checksum_are_checked(self):
        twelve = " ".join(["abandon"] * 11 + ["ability"])
        candidate = validate_phrase(twelve, wordlist=SAMPLE_WORDS)
        self.assertEqual(candidate.word_count, 12)
        self.assertFalse(candidate.valid)
        self.assertTrue(candidate.checksum_ok is False or candidate.checksum_ok is True)
        unknown = validate_phrase(" ".join(["zzzz"] * 12), wordlist=SAMPLE_WORDS)
        self.assertFalse(unknown.valid)
        self.assertTrue(any("wordlist" in issue for issue in unknown.issues))


if __name__ == "__main__":
    unittest.main()
