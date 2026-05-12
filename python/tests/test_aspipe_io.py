# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Archive io and round-trip tests for the .aspipe v0 format."""

from __future__ import annotations

import io
import tarfile
from pathlib import Path

import pandas as pd
import pytest
import zstandard
from pydantic import ValidationError

from animalsensepipe.session.io import load, save


def _decompress_and_list(path: Path) -> list[str]:
    raw = path.read_bytes()
    decompressed = zstandard.ZstdDecompressor().decompress(raw)
    with tarfile.open(fileobj=io.BytesIO(decompressed), mode="r:") as tar:
        return [m.name for m in tar.getmembers()]


def test_save_produces_valid_archive(make_session, tmp_aspipe_path) -> None:
    session = make_session()
    save(session, tmp_aspipe_path)
    assert tmp_aspipe_path.exists()
    members = _decompress_and_list(tmp_aspipe_path)
    assert any(m.endswith("manifest.yaml") for m in members)


def test_save_archive_filename_uses_session_id(
    make_session, tmp_path: Path
) -> None:
    session = make_session()
    out_dir = tmp_path / "out"
    out_dir.mkdir()
    written = save(session, out_dir)
    assert str(session.manifest.session_id) in written.name
    assert written.suffix == ".aspipe"


def test_save_writes_INTEGRITY_file(make_session, tmp_aspipe_path) -> None:
    session = make_session()
    save(session, tmp_aspipe_path)
    members = _decompress_and_list(tmp_aspipe_path)
    assert any(m.endswith("INTEGRITY") for m in members)


def test_save_writes_manifest_yaml(make_session, tmp_aspipe_path) -> None:
    session = make_session()
    save(session, tmp_aspipe_path)
    members = _decompress_and_list(tmp_aspipe_path)
    assert any(m.endswith("manifest.yaml") for m in members)


def test_save_writes_samples_parquet_per_pack(
    make_session, tmp_aspipe_path
) -> None:
    session = make_session()
    save(session, tmp_aspipe_path)
    members = _decompress_and_list(tmp_aspipe_path)
    assert any(m.endswith("samples/animal_pack_01.parquet") for m in members)
    assert any(m.endswith("samples/site_pack_01.parquet") for m in members)


def test_load_reads_back_saved_session(make_session, tmp_aspipe_path) -> None:
    saved = make_session()
    save(saved, tmp_aspipe_path)
    loaded = load(tmp_aspipe_path)
    assert loaded.manifest == saved.manifest
    assert loaded.animal_baselines == saved.animal_baselines
    assert loaded.site_baselines == saved.site_baselines
    assert loaded.events == saved.events
    assert set(loaded.samples.keys()) == set(saved.samples.keys())


def test_load_raises_for_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load(tmp_path / "nope.aspipe")


def test_load_raises_for_non_zstd_input(tmp_path: Path) -> None:
    bogus = tmp_path / "bogus.aspipe"
    bogus.write_bytes(b"this is not zstd-compressed at all")
    with pytest.raises(ValueError):
        load(bogus)


def test_load_raises_for_corrupt_archive(tmp_path: Path) -> None:
    # zstd-compress a tar that has no manifest.yaml.
    bogus = tmp_path / "corrupt.aspipe"
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:") as tar:
        info = tarfile.TarInfo(name="random.txt")
        data = b"hello"
        info.size = len(data)
        tar.addfile(info, io.BytesIO(data))
    compressed = zstandard.ZstdCompressor().compress(buf.getvalue())
    bogus.write_bytes(compressed)
    with pytest.raises(ValueError):
        load(bogus)


def test_load_raises_for_invalid_manifest(tmp_path: Path) -> None:
    bogus = tmp_path / "badmanifest.aspipe"
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:") as tar:
        bad_yaml = b"schema_version: aspipe-v0\n"  # missing session_id, etc.
        info = tarfile.TarInfo(name="manifest.yaml")
        info.size = len(bad_yaml)
        tar.addfile(info, io.BytesIO(bad_yaml))
    compressed = zstandard.ZstdCompressor().compress(buf.getvalue())
    bogus.write_bytes(compressed)
    with pytest.raises(ValidationError):
        load(bogus)


def test_roundtrip_manifest_preserved(make_session, tmp_aspipe_path) -> None:
    saved = make_session()
    save(saved, tmp_aspipe_path)
    loaded = load(tmp_aspipe_path)
    assert loaded.manifest == saved.manifest


def test_roundtrip_baselines_preserved(make_session, tmp_aspipe_path) -> None:
    saved = make_session()
    save(saved, tmp_aspipe_path)
    loaded = load(tmp_aspipe_path)
    assert loaded.animal_baselines == saved.animal_baselines
    assert loaded.site_baselines == saved.site_baselines


def test_roundtrip_eventlog_preserved(make_session, tmp_aspipe_path) -> None:
    saved = make_session()
    save(saved, tmp_aspipe_path)
    loaded = load(tmp_aspipe_path)
    assert loaded.events == saved.events


def test_roundtrip_samples_dataframe_preserved(
    make_session, tmp_aspipe_path
) -> None:
    saved = make_session()
    save(saved, tmp_aspipe_path)
    loaded = load(tmp_aspipe_path)
    for pack_id, df in saved.samples.items():
        back = loaded.samples[pack_id]
        pd.testing.assert_frame_equal(
            back.reset_index(drop=True), df.reset_index(drop=True)
        )
