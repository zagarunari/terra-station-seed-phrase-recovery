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
