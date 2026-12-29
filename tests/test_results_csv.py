# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from collection_check import __main__ as command
from collection_check import config, results_csv, skill

ROOT = Path(__file__).resolve().parent.parent

TEMPLATE = """matchType,date,playerA1,playerA1Id,teamAGame1,teamBGame1
S,2026-04-11,"O'Nealy, Morgan",P-7K3M-QX9H,11,4
S,2026-04-12,Avery Example,P-4N8D-2VQB,11,9
"""

PAGE = """# Match results CSV

```csv
matchType,date,playerA1,playerA1Id,teamAGame1,teamBGame1
S,2026-04-12,Avery Example,P-4N8D-2VQB,11,9
```

| Column | Required | What to enter |
| --- | --- | --- |
| `matchType` | Yes | `S` or `D`. |
| `date` | Yes | The date. |
| `playerA1` | No | A name. |
| `playerA1Id` | Yes | An ID. |
| `teamAGame1`, `teamBGame1` | Yes | Game 1. |

| What went wrong | How to fix it | Code |
| --- | --- | --- |
| The date is wrong. | Enter `2026-04-11`. | `invalid_date` |
| The game is a tie. | Check the score. | `tie` |
| The game was won by one point. | Check the score. | `not_won_by_two` |
| The game went past the cap. | Check the score. | `above_score_cap` |
| The game could not end at the cap. | Check the score. | `capped_score_unreachable` |

| Problem with the file | How to fix it | Code |
| --- | --- | --- |
| It has no rows. | Add one. | `no_rows` |
"""

FORMAT = """# CSV results format

## The columns

| Problem | Example | Code | Columns |
| --- | --- | --- | --- |
| Not this table | x | `not_this_one` | `date` |

## Common errors

| Problem | Example | Code | Columns |
| --- | --- | --- | --- |
| Wrong date | `2026/04/11` | `invalid_date` | `date` |
| Impossible date | `2026-02-30` | `invalid_date` | `date` |
| Tied game | 11-11 | `tie` | that game's two columns |

## How the upload works
"""


# The codes _game_issue returns that the backend's Common errors table omits.
OMITTED_CODES = ("not_won_by_two", "above_score_cap", "capped_score_unreachable")


def offline(page: str = PAGE, template: str = TEMPLATE) -> list[str]:
    return results_csv.check_page(page, template.encode())


def online(
    page: str = PAGE,
    template: str = TEMPLATE,
    backend_template: str = TEMPLATE,
    backend_format: str = FORMAT,
    reviewed: str = FORMAT,
) -> list[str]:
    return results_csv.check_backend(
        page,
        template.encode(),
        backend_template.encode(),
        backend_format.encode(),
        hashlib.sha256(reviewed.encode()).hexdigest(),
    )


def test_a_matching_page_passes() -> None:
    assert offline() == []
    assert online() == []


def test_a_renamed_column_fails() -> None:
    problems = offline(PAGE.replace("| `date` |", "| `played` |"))
    assert problems == [
        "the page's column 2 is `played`, but the template's is `date`",
    ]


def test_a_missing_column_fails() -> None:
    problems = offline(PAGE.replace("| `teamAGame1`, `teamBGame1` |", "| `teamAGame1` |"))
    assert problems == ["the page's column 6 is missing, but the template's is `teamBGame1`"]


def test_an_extra_column_fails() -> None:
    problems = offline(PAGE.replace("`teamBGame1` |", "`teamBGame1`, `notes` |"))
    assert problems == ["the page's column 7 is `notes`, but the template's is missing"]


def test_reordered_columns_fail() -> None:
    problems = offline(PAGE.replace("`teamAGame1`, `teamBGame1` |", "`teamBGame1`, `teamAGame1` |"))
    assert problems == ["the page's column 5 is `teamBGame1`, but the template's is `teamAGame1`"]


def test_a_column_row_with_no_name_fails() -> None:
    problems = offline(PAGE.replace("| `date` | Yes |", "| date | Yes |"))
    assert "row 2 of the page's column table names no column" in problems


def test_a_missing_column_table_fails() -> None:
    problems = offline(PAGE.replace("| Column |", "| Name |"))
    assert problems == ["the page: no table with a 'Column' column"]


def test_a_changed_example_line_fails() -> None:
    problems = offline(PAGE.replace("P-4N8D-2VQB,11,9", "P-4N8D-2VQB,11,8"))
    assert problems == ["line 2 of the page's csv example is not a line of the template"]


def test_an_example_without_the_header_first_fails() -> None:
    header = TEMPLATE.splitlines()[0]
    problems = offline(PAGE.replace(f"```csv\n{header}\n", "```csv\n"))
    assert "the page's csv example does not start with the template's header" in problems


def test_an_example_with_only_the_header_fails() -> None:
    row = TEMPLATE.splitlines()[2]
    assert offline(PAGE.replace(f"{row}\n", "")) == ["the page's csv example has no match row"]


def test_a_missing_example_fails() -> None:
    problems = offline(PAGE.replace("```csv", "```text"))
    assert problems == ["the page has no csv example"]


def test_an_empty_template_fails() -> None:
    assert offline(template="") == ["the template has no header"]


def test_a_template_that_is_not_utf8_fails() -> None:
    assert results_csv.check_page(PAGE, b"\xff\xfe") == ["the template is not UTF-8"]


def test_changed_template_bytes_fail() -> None:
    problems = online(template=TEMPLATE.replace("\n", "\r\n"))
    assert problems == ["the template is not the backend's, byte for byte"]


def test_a_code_the_page_lacks_fails() -> None:
    page = PAGE.replace("| The game is a tie. | Check the score. | `tie` |\n", "")
    assert online(page) == ["the page's row error table lacks the code `tie`"]


def test_a_code_the_backend_lacks_fails() -> None:
    problems = online(PAGE.replace("`tie`", "`tied`"))
    assert problems == [
        "the page's row error table lacks the code `tie`",
        "the backend's Common errors table has no code `tied`",
    ]


@pytest.mark.parametrize("code", OMITTED_CODES)
def test_a_page_without_a_code_the_backend_table_omits_fails(code: str) -> None:
    """The backend returns the code, but its Common errors table omits it."""
    page = "".join(line for line in PAGE.splitlines(keepends=True) if f"`{code}`" not in line)
    assert page != PAGE
    assert online(page) == [f"the page's row error table lacks the code `{code}`"]


def test_an_omitted_code_passes_once_the_backend_lists_it() -> None:
    tie = "| Tied game | 11-11 | `tie` | that game's two columns |\n"
    changed = FORMAT.replace(
        tie, tie + "| Won by one | 11-10 | `not_won_by_two` | that game's two columns |\n"
    )
    assert changed != FORMAT
    assert online(backend_format=changed, reviewed=changed) == []


@pytest.mark.parametrize("code", OMITTED_CODES)
def test_the_real_page_explains_each_game_score_code(code: str) -> None:
    """With a target of 11: 11-10 at win by 2, and 16-14 and 15-12 with a cap of 15."""
    page = (ROOT / "pages" / "match-results-csv.md").read_text(encoding="utf-8")
    codes = [row["Code"] for row in skill.table(page, "What went wrong")]
    assert f"`{code}`" in codes


@pytest.mark.parametrize("name", ["match-results-csv.md", "submission-format.md"])
def test_no_page_says_the_upload_form_lacks_win_by_or_a_score_cap(name: str) -> None:
    page = (ROOT / "pages" / name).read_text(encoding="utf-8")
    assert "no choice yet" not in page
    assert "does not offer this choice yet" not in page


def test_an_error_row_without_one_code_fails() -> None:
    problems = online(PAGE.replace("| `tie` |", "| tie |"))
    assert "row 2 of the page's row error table does not hold one code" in problems


def test_a_backend_code_with_a_note_after_it_counts_as_that_code() -> None:
    noted = FORMAT.replace("| `tie` |", "| `tie` (the row is a `duplicate`) |")
    assert noted != FORMAT
    assert online(backend_format=noted, reviewed=noted) == []


def test_a_changed_format_document_fails() -> None:
    problems = online(backend_format=FORMAT + "\nA new rule.\n")
    assert len(problems) == 1
    assert "not the version this page was last reviewed against" in problems[0]


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        (
            "## Common errors",
            "## Errors",
            "the backend's format document: no section 'Common errors'",
        ),
        (
            "## Common errors\n\n| Problem |",
            "## Common errors\n\n| Trouble |",
            "the backend's format document: no table with a 'Problem' column",
        ),
        (
            "## Common errors\n\n| Problem | Example | Code |",
            "## Common errors\n\n| Problem | Example | Name |",
            "the backend's Common errors table has no 'Code' column",
        ),
    ],
)
def test_a_missing_backend_table_fails(old: str, new: str, problem: str) -> None:
    changed = FORMAT.replace(old, new)
    assert problem in online(backend_format=changed, reviewed=changed)


def test_a_missing_error_table_fails() -> None:
    problems = online(PAGE.replace("| What went wrong |", "| Trouble |"))
    assert problems == ["the page: no table with a 'What went wrong' column"]


def test_an_empty_error_table_fails() -> None:
    rows = [line for line in FORMAT.splitlines() if "`invalid_date`" in line or "`tie`" in line]
    changed = FORMAT
    for row in rows:
        changed = changed.replace(f"{row}\n", "")
    problems = online(backend_format=changed, reviewed=changed)
    assert "the backend's Common errors table has no rows" in problems


def test_the_real_page_matches_the_real_template() -> None:
    page = (ROOT / "pages" / "match-results-csv.md").read_text(encoding="utf-8")
    template = (ROOT / "pages" / "match-results-template.csv").read_bytes()
    assert results_csv.check_page(page, template) == []


def serve(monkeypatch: pytest.MonkeyPatch, files: dict[str, bytes]) -> None:
    """Answer the command's downloads with files, by URL, with no network."""

    def download(url: str, dest: Path) -> None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(files[url])

    monkeypatch.setattr(command.releases, "download", download)


def test_the_command_prints_each_problem_and_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    pin = config.load(ROOT / "collection.toml")
    serve(
        monkeypatch,
        {pin.csv_template_url: b"changed\n", pin.csv_format_url: FORMAT.encode()},
    )
    monkeypatch.setattr(command, "WORKDIR", tmp_path)
    assert command.main(["csv"]) == 1
    lines = capsys.readouterr().err.splitlines()
    assert "the template is not the backend's, byte for byte" in lines
    assert any("last reviewed against" in line for line in lines)


def test_the_command_fails_when_a_file_is_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(command, "RESULTS_PAGE", tmp_path / "match-results-csv.md")
    assert command.main(["csv"]) == 1
    assert capsys.readouterr().err == "match-results-csv.md is missing\n"
