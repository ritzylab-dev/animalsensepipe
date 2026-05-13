# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""CLI integration tests for `animalsensepipe trace verify`."""

from __future__ import annotations

import io
import tarfile
from pathlib import Path

import zstandard
from typer.testing import CliRunner

from animalsensepipe.cli import app
from animalsensepipe.session.io import save

runner = CliRunner()


def _save_clean(make_session, tmp_path: Path) -> Path:
    out = tmp_path / "session.aspipe"
    save(make_session(), out)
    return out


def _tamper(path: Path) -> None:
    """Decompress, change one inner-file byte, re-compress to the same path."""
    raw = path.read_bytes()
    decompressed = zstandard.ZstdDecompressor().decompress(raw)
    in_buf = io.BytesIO(decompressed)
    out_buf = io.BytesIO()
    with (
        tarfile.open(fileobj=in_buf, mode="r:") as src,
        tarfile.open(fileobj=out_buf, mode="w:") as dst,
    ):
        for member in src.getmembers():
            data = b""
            if member.isfile():
                f = src.extractfile(member)
                assert f is not None
                data = f.read()
                if member.name.endswith("animal_pack_01.parquet") and data:
                    data = data[:-1] + bytes([(data[-1] ^ 0xFF) & 0xFF])
            new_info = tarfile.TarInfo(name=member.name)
            new_info.size = len(data)
            new_info.mtime = member.mtime
            new_info.mode = member.mode
            new_info.type = member.type
            dst.addfile(new_info, io.BytesIO(data))
    path.write_bytes(zstandard.ZstdCompressor().compress(out_buf.getvalue()))


def test_trace_verify_clean_archive_exits_0(make_session, tmp_path: Path) -> None:
    archive = _save_clean(make_session, tmp_path)
    result = runner.invoke(app, ["trace", "verify", str(archive)])
    assert result.exit_code == 0, result.output


def test_trace_verify_clean_archive_prints_pass(
    make_session, tmp_path: Path
) -> None:
    archive = _save_clean(make_session, tmp_path)
    result = runner.invoke(app, ["trace", "verify", str(archive)])
    out = result.output.upper()
    assert "OK" in out or "PASS" in out


def test_trace_verify_missing_file_exits_2(tmp_path: Path) -> None:
    missing = tmp_path / "nope.aspipe"
    result = runner.invoke(app, ["trace", "verify", str(missing)])
    assert result.exit_code == 2
    assert "not found" in result.output.lower()


def test_trace_verify_modified_file_exits_1(
    make_session, tmp_path: Path
) -> None:
    archive = _save_clean(make_session, tmp_path)
    _tamper(archive)
    result = runner.invoke(app, ["trace", "verify", str(archive)])
    assert result.exit_code == 1, result.output
    assert "animal_pack_01.parquet" in result.output


def test_trace_verify_invalid_manifest_exits_1(tmp_path: Path) -> None:
    archive = tmp_path / "badmanifest.aspipe"
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:") as tar:
        bad_yaml = b"schema_version: aspipe-v0\n"  # missing required fields
        info = tarfile.TarInfo(name="manifest.yaml")
        info.size = len(bad_yaml)
        tar.addfile(info, io.BytesIO(bad_yaml))
    archive.write_bytes(zstandard.ZstdCompressor().compress(buf.getvalue()))
    result = runner.invoke(app, ["trace", "verify", str(archive)])
    assert result.exit_code == 1, result.output


def test_trace_verify_non_zstd_input_exits_1(tmp_path: Path) -> None:
    archive = tmp_path / "garbage.aspipe"
    archive.write_bytes(b"not a real zstd archive at all")
    result = runner.invoke(app, ["trace", "verify", str(archive)])
    assert result.exit_code == 1, result.output
