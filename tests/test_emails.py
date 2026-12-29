# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

import pytest

from builder import emails

OFF = "<!--email_off-->"
ON = "<!--/email_off-->"


@pytest.mark.parametrize(
    ("html", "expected"),
    [
        pytest.param(
            "<p>Email <code>security@example.com</code>.</p>",
            f"<p>Email <code>{OFF}security@example.com{ON}</code>.</p>",
            id="text",
        ),
        pytest.param(
            "<li>a.b+c@one.example.com, d@two.example.</li>",
            f"<li>{OFF}a.b+c@one.example.com{ON}, {OFF}d@two.example{ON}.</li>",
            id="two addresses and a full stop",
        ),
        pytest.param(
            '<p><a class="x" href="mailto:help@example.com">Email us</a> now</p>',
            f'<p>{OFF}<a class="x" href="mailto:help@example.com">Email us</a>{ON} now</p>',
            id="mailto link",
        ),
        pytest.param(
            '<a href="../support/"><b>help@example.com</b></a>',
            f'{OFF}<a href="../support/"><b>help@example.com</b></a>{ON}',
            id="address as link text",
        ),
        pytest.param(
            '<a href="&#109;ailto&#58;help&#64;example&#46;com">help&#64;example&#46;com</a>',
            f'{OFF}<a href="&#109;ailto&#58;help&#64;example&#46;com">'
            f"help&#64;example&#46;com</a>{ON}",
            id="link as character references",
        ),
        pytest.param(
            '<a href="/x/">x</a> help@example.com <a href="/y/">y</a>',
            f'<a href="/x/">x</a> {OFF}help@example.com{ON} <a href="/y/">y</a>',
            id="between two links",
        ),
        pytest.param(
            '<abbr title="a > b@example.com">help@example.com</abbr>',
            f'<abbr title="a > b@example.com">{OFF}help@example.com{ON}</abbr>',
            id="tag with > in an attribute",
        ),
        pytest.param(
            '<a title="</a>" href="mailto:a@b.example">m</a>',
            f'{OFF}<a title="</a>" href="mailto:a@b.example">m</a>{ON}',
            id="link with an end tag in an attribute",
        ),
        pytest.param(
            '<a href="/x/"><img alt="</a> a@b.example"></a>',
            f'{OFF}<a href="/x/"><img alt="</a> a@b.example"></a>{ON}',
            id="link with an end tag in an attribute of its content",
        ),
        pytest.param(
            '<a href="mailto:a%40b.example">mail</a>',
            f'{OFF}<a href="mailto:a%40b.example">mail</a>{ON}',
            id="mailto link with an escaped at sign",
        ),
        pytest.param(
            "<a class='x' HREF='&#109;ailto&#58;a%40b.example'>mail</a>",
            f"{OFF}<a class='x' HREF='&#109;ailto&#58;a%40b.example'>mail</a>{ON}",
            id="mailto link as character references with an escaped at sign",
        ),
    ],
)
def test_an_address_is_wrapped(html: str, expected: str) -> None:
    result = emails.keep_readable(html)
    assert result == expected
    assert result.replace(OFF, "").replace(ON, "") == html


@pytest.mark.parametrize(
    "html",
    [
        "<p>No address, only an @ sign and P-7K3M-QX9H.</p>",
        '<input value="help@example.com">',
        "<input value='> help@example.com'>",
        "<head><title>help@example.com</title></head>",
        '<script type="module">const a = "<p>help@example.com</p>";</script>',
        "<style>/* help@example.com */</style>",
        "<noscript>help@example.com</noscript>",
        "<TEXTAREA>help@example.com</TEXTAREA>",
        "<!-- <p>help@example.com</p> -->",
        '<a href="/support/">Support</a>',
        '<a href="/support/">A mailto: link</a>',
        '<a title=" href=mailto:x" href="/support/">Support</a>',
    ],
)
def test_the_rest_of_the_page_is_unchanged(html: str) -> None:
    assert emails.keep_readable(html) == html


def test_a_header_is_not_a_head() -> None:
    html = "<header>help@example.com</header>"
    assert emails.keep_readable(html) == f"<header>{OFF}help@example.com{ON}</header>"


def test_only_the_html_pages_of_a_site_change(tmp_path: Path) -> None:
    (tmp_path / "support").mkdir()
    page = tmp_path / "support" / "index.html"
    page.write_bytes("<p>\u00e9 help@example.com</p>\r\n".encode())
    text = tmp_path / "llms.txt"
    text.write_text("help@example.com", encoding="utf-8")
    emails.keep_site_readable(tmp_path)
    assert page.read_bytes() == f"<p>\u00e9 {OFF}help@example.com{ON}</p>\r\n".encode()
    assert text.read_text(encoding="utf-8") == "help@example.com"
