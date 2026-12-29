# SPDX-License-Identifier: Apache-2.0
"""Keep email addresses readable on the published pages.

The host serves the site through Cloudflare, which replaces each email
address in a page with a placeholder that only a script can turn back.
It leaves an address alone between two documented comments, so the build
puts them around every address.
"""

from __future__ import annotations

import html as html_text
import re
from pathlib import Path

OFF = "<!--email_off-->"
ON = "<!--/email_off-->"

# Loose on purpose: an extra pair of comments around other text does no harm.
ADDRESS = r"[\w.%+-]+@[\w-]+(?:\.[\w-]+)+"

# The first alternative that matches at a position wins, so an address is
# found as text only outside every tag and every element named here.
PARTS = re.compile(
    rf"""
      <!--.*?-->
    | <(?P<raw>head|script|style|noscript|textarea|xmp)(?=[\s/>]).*?</(?P=raw)\s*>
    | (?P<link><a(?=[\s>]).*?</a\s*>)
    | </?[a-z](?:[^>"']|"[^"]*"|'[^']*')*+>
    | (?P<address>(?<![\w.%+-]){ADDRESS})
    """,
    re.DOTALL | re.IGNORECASE | re.VERBOSE,
)


def keep_readable(html: str) -> str:
    """Put the comments around each address in the text, and each link that holds one."""

    def wrap(match: re.Match[str]) -> str:
        part = match.group()
        link = match["link"]
        # Markdown writes the address in a link as character references.
        if match["address"] or (link and re.search(ADDRESS, html_text.unescape(link))):
            return f"{OFF}{part}{ON}"
        return part

    return PARTS.sub(wrap, html)


def keep_site_readable(site: Path) -> None:
    """Rewrite each HTML page under site that shows an address."""
    for path in site.rglob("*.html"):
        # Bytes, so that line endings stay as they are.
        before = path.read_bytes().decode("utf-8")
        after = keep_readable(before)
        if after != before:
            path.write_bytes(after.encode("utf-8"))
