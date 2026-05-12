# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Integrity-chain tests for the .aspipe v0 format."""

from __future__ import annotations

from pathlib import Path

from animalsensepipe.session.integrity import (
    IntegrityChain,
    parse_integrity_file,
    verify,
)


def _make_archive_dir(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / "manifest.yaml").write_text("schema_version: aspipe-v0\n")
    (root / "samples").mkdir()
    (root / "samples" / "animal_pack_01.parquet").write_bytes(b"\x00\x01\x02")
    (root / "samples" / "site_pack_01.parquet").write_bytes(b"\x03\x04\x05")
    (root / "calibration").mkdir()
    (root / "calibration" / "animal_baseline.json").write_text("[]")
    (root / "calibration" / "site_baseline.json").write_text("[]")
    (root / "events").mkdir()
    (root / "events" / "eventlog.jsonl").write_text("")
    return root


def test_integrity_chain_deterministic(tmp_path: Path) -> None:
    archive = _make_archive_dir(tmp_path / "a")
    chain1 = IntegrityChain.compute(archive)
    chain2 = IntegrityChain.compute(archive)
    assert chain1["chain_hash"] == chain2["chain_hash"]
    assert chain1["files"] == chain2["files"]


def test_integrity_chain_order_is_lexicographic(tmp_path: Path) -> None:
    archive = _make_archive_dir(tmp_path / "a")
    chain = IntegrityChain.compute(archive)
    paths = list(chain["files"].keys())
    assert paths == sorted(paths)


def test_integrity_chain_changes_on_modification(tmp_path: Path) -> None:
    archive = _make_archive_dir(tmp_path / "a")
    before = IntegrityChain.compute(archive)["chain_hash"]
    target = archive / "samples" / "animal_pack_01.parquet"
    target.write_bytes(b"\x00\x01\x99")  # one byte changed
    after = IntegrityChain.compute(archive)["chain_hash"]
    assert before != after


def test_integrity_chain_changes_on_extra_file(tmp_path: Path) -> None:
    archive = _make_archive_dir(tmp_path / "a")
    before = IntegrityChain.compute(archive)["chain_hash"]
    (archive / "events" / "extra.jsonl").write_text("{}")
    after = IntegrityChain.compute(archive)["chain_hash"]
    assert before != after


def test_integrity_chain_changes_on_missing_file(tmp_path: Path) -> None:
    archive = _make_archive_dir(tmp_path / "a")
    before = IntegrityChain.compute(archive)["chain_hash"]
    (archive / "events" / "eventlog.jsonl").unlink()
    after = IntegrityChain.compute(archive)["chain_hash"]
    assert before != after


def test_integrity_file_format_parseable(tmp_path: Path) -> None:
    archive = _make_archive_dir(tmp_path / "a")
    chain = IntegrityChain.compute(archive)
    text = IntegrityChain.format_integrity_file(chain)
    parsed = parse_integrity_file(text)
    assert parsed["chain_hash"] == chain["chain_hash"]
    assert parsed["files"] == chain["files"]


def test_integrity_verify_returns_pass_for_clean(tmp_path: Path) -> None:
    archive = _make_archive_dir(tmp_path / "a")
    chain = IntegrityChain.compute(archive)
    (archive / "INTEGRITY").write_text(IntegrityChain.format_integrity_file(chain))
    result = verify(archive)
    assert result.ok is True
    assert result.failures == []


def test_integrity_verify_returns_fail_for_modified(tmp_path: Path) -> None:
    archive = _make_archive_dir(tmp_path / "a")
    chain = IntegrityChain.compute(archive)
    (archive / "INTEGRITY").write_text(IntegrityChain.format_integrity_file(chain))
    # Tamper with one file post-hoc.
    (archive / "samples" / "animal_pack_01.parquet").write_bytes(b"tampered")
    result = verify(archive)
    assert result.ok is False
    failure_paths = [f.path for f in result.failures]
    assert "samples/animal_pack_01.parquet" in failure_paths
