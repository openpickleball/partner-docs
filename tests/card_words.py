# SPDX-License-Identifier: Apache-2.0
"""The words that say rating cards are off in production."""

from __future__ import annotations

import re

CARDS_OFF = re.compile(
    r"\bcards?\b[^.]*\b(?:is|are)\b[^.]*\b(?:off|not (?:yet )?on)\b"
    r"|\b(?:before|until|not)\b[^.]*\bcards (?:are )?on\b"
    r"|production[^.]*Rating not available|Rating not available[^.]*production",
    re.IGNORECASE,
)
