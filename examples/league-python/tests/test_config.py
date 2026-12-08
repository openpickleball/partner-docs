# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

import httpx
import pytest

from league_example.__main__ import main
from league_example.config import ConfigError, from_env
from league_example.store import load
from tests.conftest import BASE_URL, FakeOpen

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


@pytest.mark.parametrize("url", ["http://xn--zz", "http://a\x01b"])
def test_a_base_url_httpx_cannot_use_is_refused(url: str) -> None:
    with pytest.raises(ConfigError, match="OPEN_BASE_URL"):
        from_env({**VALUES, "OPEN_BASE_URL": url})


@pytest.fixture
def environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in VALUES.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("OPEN_BASE_URL", BASE_URL)


@pytest.fixture
def no_space(monkeypatch: pytest.MonkeyPatch) -> None:
    def full(*args: object, **kwargs: object) -> tuple[int, str]:
        raise OSError(28, "No space left on device")

    monkeypatch.setattr("tempfile.mkstemp", full)


@pytest.mark.usefixtures("environment")
def test_main_exits_1_on_an_answer_of_the_wrong_shape_and_keeps_the_state(
    fake: FakeOpen, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    fake.shapes = {"/api/v1/partner/matches": {"detail": "Not found."}}
    state = tmp_path / "state.json"
    assert main(["--state", str(state)], transport=httpx.MockTransport(fake.handler)) == 1
    assert "did not have the expected shape" in caplog.text
    assert load(state).matches["example-league-1"].outcome == "recorded"


@pytest.mark.usefixtures("environment", "no_space")
def test_main_exits_1_when_the_state_cannot_be_saved(
    fake: FakeOpen, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    state = tmp_path / "state.json"
    assert main(["--state", str(state)], transport=httpx.MockTransport(fake.handler)) == 1
    assert f"The state file {state} cannot be saved" in caplog.text
    assert "Traceback" not in caplog.text


@pytest.mark.usefixtures("environment", "no_space")
def test_a_save_failure_after_a_stop_reports_both(
    fake: FakeOpen, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    fake.organizers = []
    state = tmp_path / "state.json"
    assert main(["--state", str(state)], transport=httpx.MockTransport(fake.handler)) == 1
    stopped = caplog.text.index("The run stopped")
    unsaved = caplog.text.index(f"The state file {state} cannot be saved")
    assert stopped < unsaved
