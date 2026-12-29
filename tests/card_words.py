# SPDX-License-Identifier: Apache-2.0
"""The words that say rating cards are off in production."""

from __future__ import annotations

import re

CARDS_OFF = re.compile(
    # Cards are off, cards aren't on yet, cards are not live.
    r"\bcards?\b[^.]*\b(?:is|are)\b[^.]*\boff\b"
    r"|\bcards?\b[^.]*\b(?:is|are)(?:n't| not)(?: yet)? (?:on|live)\b"
    # Before cards are on, not turned cards on, not turned on cards.
    r"|(?:\b(?:before|until|not)|n't)\b[^.]*\b(?:cards are (?:on|live)"
    r"|turn(?:s|ed)? (?:(?:rating )?cards on|on (?:rating )?cards))\b"
    r"|production[^.]*Rating not available|Rating not available[^.]*production",
    re.IGNORECASE,
)
