# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Smoke tests for the animalsensepipe CLI surface.

Every claimed command must exist and respond. Most respond with a
`not yet implemented` message; commands that take a file argument exit 2
when the file is missing.
"""

from pathlib import Path

from typer.testing import CliRunner

import animalsensepipe
from animalsensepipe.cli import app

runner = CliRunner()


def test_version_flag_prints_version() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert animalsensepipe.__version__ in result.stdout
    assert "animalsensepipe" in result.stdout


def test_init_stub() -> None:
    result = runner.invoke(app, ["init", "--kit", "collar-v0"])
    assert result.exit_code == 0
    assert "not yet implemented" in result.stdout
    assert "collar-v0" in result.stdout


def test_deploy_stub() -> None:
    result = runner.invoke(
        app, ["deploy", "--location", "home", "--animal", "max"]
    )
    assert result.exit_code == 0
    assert "not yet implemented" in result.stdout
    assert "home" in result.stdout
    assert "max" in result.stdout


def test_run_missing_config_exits_2(tmp_path: Path) -> None:
    missing = tmp_path / "nope.yaml"
    result = runner.invoke(app, ["run", "--config", str(missing)])
    assert result.exit_code == 2
    assert "Config file not found" in result.output


def test_run_stub_with_existing_config(tmp_path: Path) -> None:
    config = tmp_path / "session.yaml"
    config.write_text("# placeholder\n")
    result = runner.invoke(app, ["run", "--config", str(config)])
    assert result.exit_code == 0
    assert "not yet implemented" in result.stdout


def test_trace_verify_missing_file_exits_2(tmp_path: Path) -> None:
    missing = tmp_path / "nope.aspipe"
    result = runner.invoke(app, ["trace", "verify", str(missing)])
    assert result.exit_code == 2
    assert "Session file not found" in result.output


def test_trace_verify_stub_with_existing_file(tmp_path: Path) -> None:
    session = tmp_path / "session.aspipe"
    session.write_bytes(b"placeholder")
    result = runner.invoke(app, ["trace", "verify", str(session)])
    assert result.exit_code == 0
    assert "not yet implemented" in result.stdout


def test_trace_report_stub(tmp_path: Path) -> None:
    session = tmp_path / "session.aspipe"
    session.write_bytes(b"placeholder")
    result = runner.invoke(
        app,
        ["trace", "report", "--compliance", "baseline", str(session)],
    )
    assert result.exit_code == 0
    assert "not yet implemented" in result.stdout
