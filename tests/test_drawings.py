# SPDX-License-Identifier: Apache-2.0
"""The drawings in pages/: CONTRIBUTING.md, "Drawings", has the rules."""

from __future__ import annotations

import re
from pathlib import Path
from xml.etree import ElementTree

import pytest

PAGES = Path(__file__).resolve().parent.parent / "pages"
SVG = "{http://www.w3.org/2000/svg}"
EXPECTED = {
    "guides/images/log-in-with-open.svg": "guides/account-linking.md",
    "images/choose-an-option.svg": "start-here.md",
    "images/match-to-rating.svg": "submitted-matches.md",
    "images/sandbox-to-production.svg": "getting-approved.md",
    "images/verify-an-organizer.svg": "start-here.md",
}
DRAWINGS = sorted({*PAGES.rglob("*.svg"), *(PAGES / name for name in EXPECTED)})
ELEMENTS = {
    *("svg", "title", "desc", "style", "defs", "marker", "g", "rect", "path", "line"),
    *("polygon", "circle", "text", "tspan"),
}
ATTRIBUTES = {
    *("class", "d", "height", "id", "marker-end", "markerHeight", "markerUnits", "markerWidth"),
    *("orient", "refX", "refY", "rx", "viewBox", "width", "x", "x1", "x2", "y", "y1", "y2"),
}
# What can load something. A backslash can hide any of the others in CSS.
LOADS = re.compile(
    r"\\|//|@import|@font-face|image-set|image\(|src\(|url\((?!#[\w-]+\))", re.IGNORECASE
)
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+\.svg)\)(?:\{([^}]*)\})?")
# What would go stale, or what a partner should not show players.
STALE = re.compile(
    r"(?i:trial period|provisional|cards? (?:are|is) off|not available)"
    r"|\bv?\d+\.\d+"
    r"|\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\b"
)

each_drawing = pytest.mark.parametrize(
    "drawing", DRAWINGS, ids=lambda path: path.relative_to(PAGES).as_posix()
)


def shown() -> list[tuple[str, str, str, str]]:
    """Each drawing a page shows: the drawing, the page, the alt text, the attributes."""
    return [
        (
            (page.parent / match[2]).resolve().relative_to(PAGES).as_posix(),
            page.relative_to(PAGES).as_posix(),
            match[1],
            match[3] or "",
        )
        for page in sorted(PAGES.rglob("*.md"))
        for match in IMAGE.finditer(page.read_text())
    ]


def words(drawing: Path) -> str:
    """All the text a reader sees, with a line break read as a space."""
    root = ElementTree.parse(drawing).getroot()
    parts = [t for e in root.iter() if e.tag != f"{SVG}style" for t in (e.text, e.tail) if t]
    return " ".join(" ".join(parts).split())


def test_each_drawing_is_on_its_page_once() -> None:
    assert sorted((drawing, page) for drawing, page, _, _ in shown()) == sorted(EXPECTED.items())
    assert {path.relative_to(PAGES).as_posix() for path in DRAWINGS} == set(EXPECTED)


@each_drawing
def test_a_drawing_loads_nothing(drawing: Path) -> None:
    text = drawing.read_text()
    root = ElementTree.fromstring(text)
    assert {element.tag.removeprefix(SVG) for element in root.iter()} <= ELEMENTS
    styles = list(root.iter(f"{SVG}style"))
    assert len(styles) == 1
    assert not LOADS.search("".join(styles[0].itertext()))
    # The parsed values, so that a character reference cannot hide anything.
    for element in root.iter():
        assert set(element.attrib) <= ATTRIBUTES
        for value in element.attrib.values():
            assert not LOADS.search(value), value
    # The parser drops these, so read the file's own text.
    assert not re.search(r"<!DOCTYPE|<\?xml-stylesheet", text, re.IGNORECASE)
    assert "<!-- SPDX-License-Identifier: CC-BY-4.0 -->" in text


@pytest.mark.parametrize(
    ("before", "bad"),
    [
        ("</svg>", '<rect fill="&#117;rl(https://e.example/x#a)"/>'),
        ("</svg>", '<rect style="fill:u\\72l(https://e.example/x#a)"/>'),
        ("</svg>", '<g><style>@\\69mport "https://e.example/x.css";</style></g>'),
        ("</svg>", '<g><style>&#64;import "https://e.example/x.css";</style></g>'),
        ("</svg>", "<rect style=\"mask-image:image-set('https://e.example/x.png' 1x)\"/>"),
        ("</svg>", '<path marker-end="&#117;rl(https://e.example/x#a)"/>'),
        ("</svg>", '<path marker-end="u\\72l(https://e.example/x#a)"/>'),
        ("</style>", '@import "https://e.example/x.css";'),
        ("</style>", '@\\69mport "https://e.example/x.css";'),
    ],
)
def test_the_check_catches_a_drawing_that_loads_something(
    tmp_path: Path, before: str, bad: str
) -> None:
    good = DRAWINGS[0].read_text()
    assert good.count(before) == 1
    drawing = tmp_path / "bad.svg"
    drawing.write_text(good.replace(before, bad + before))
    with pytest.raises(AssertionError):
        test_a_drawing_loads_nothing(drawing)


@each_drawing
def test_a_drawing_is_readable_on_a_phone_and_in_both_modes(drawing: Path) -> None:
    text = drawing.read_text()
    root = ElementTree.fromstring(text)
    left, top, width, height = root.attrib["viewBox"].split()
    assert (left, top, width) == ("0", "0", "360")
    assert (root.attrib["width"], root.attrib["height"]) == (width, height)
    # Every size is a plain number of units, so none can hide in another form.
    sizes = re.findall(r"font-size\s*[:=]\s*\"?([^;\"}\s]+)", text)
    assert sizes
    for size in sizes:
        assert float(size.removesuffix("px")) >= 13, size
    assert not re.search(r"\bfont\s*:|scale\(|matrix\(", text)
    assert "@media (prefers-color-scheme: dark)" in text


@each_drawing
def test_a_page_describes_its_drawing(drawing: Path) -> None:
    name = drawing.relative_to(PAGES).as_posix()
    [(alt, attributes)] = [(alt, rest) for found, _, alt, rest in shown() if found == name]
    assert len(alt.split()) > 10
    size = re.fullmatch(r'\s*width="(\d+)" height="(\d+)"\s*', attributes)
    assert size, attributes
    height = float(ElementTree.parse(drawing).getroot().attrib["height"])
    assert int(size[2]) == round(int(size[1]) * height / 360)


@each_drawing
def test_a_drawing_holds_no_words_that_go_stale(drawing: Path) -> None:
    assert words(drawing)
    assert not STALE.search(words(drawing))


def test_the_drawings_share_one_look() -> None:
    styles = {ElementTree.parse(drawing).getroot().findtext(f"{SVG}style") for drawing in DRAWINGS}
    assert len(styles) == 1
    assert None not in styles
