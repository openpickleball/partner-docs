# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

import pytest

from league_example.__main__ import main
from league_example.config import ConfigError, from_env

VALUES = {
    "OPEN_CLIENT_ID": "made-up-client",
    "OPEN_CLIENT_SECRET": "made-up-secret-value",
    "OPEN_ORGANIZER": "G-7K3M-QX9H",
    "OPEN_EVENT": "E-3W1Y-K8BB",
}


def test_reads_the_values_with_the_default_base_url() -> None:
    config = from_env(VALUES)
    assert config.base_url == "http://localhost:8000"
    assert config.client_id == "made-up-client"
    assert config.organizer == "G-7K3M-QX9H"
    assert config.event == "E-3W1Y-K8BB"


def test_a_base_url_loses_its_trailing_slash() -> None:
    assert from_env({**VALUES, "OPEN_BASE_URL": "http://open.test/"}).base_url == "http://open.test"


def test_a_missing_value_is_named() -> None:
    values = {**VALUES, "OPEN_EVENT": " "}
    del values["OPEN_CLIENT_SECRET"]
    with pytest.raises(ConfigError, match="OPEN_CLIENT_SECRET, OPEN_EVENT"):
        from_env(values)


def test_the_secret_is_not_in_the_repr() -> None:
    assert "made-up-secret-value" not in repr(from_env(VALUES))


def test_main_exits_2_and_names_the_missing_value(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    for name in [*VALUES, "OPEN_BASE_URL"]:
        monkeypatch.delenv(name, raising=False)
    for name, value in VALUES.items():
        if name != "OPEN_ORGANIZER":
            monkeypatch.setenv(name, value)
    assert main([]) == 2
    assert "OPEN_ORGANIZER" in caplog.text


@pytest.mark.parametrize("url", ["localhost:8000", "ftp://open.test", "http://", "http://a b"])
def test_an_invalid_base_url_is_refused(url: str) -> None:
    with pytest.raises(ConfigError, match="OPEN_BASE_URL"):
        from_env({**VALUES, "OPEN_BASE_URL": url})


@pytest.mark.parametrize("value", ["nan", "inf", "-1"])
def test_max_wait_refuses_a_value_that_is_not_a_finite_count(value: str) -> None:
    with pytest.raises(SystemExit) as raised:
        main(["--max-wait", value])
    assert raised.value.code == 2


def test_main_exits_1_on_a_corrupt_state_file_and_keeps_it(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, tmp_path: Path
) -> None:
    for name, value in VALUES.items():
        monkeypatch.setenv(name, value)
    state = tmp_path / "state.json"
    state.write_text("{not json")
    assert main(["--state", str(state)]) == 1
    assert state.read_text() == "{not json"
    assert "state file" in caplog.text
