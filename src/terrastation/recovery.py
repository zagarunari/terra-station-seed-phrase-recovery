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
