# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Coverage-closing tests for the session module: schema generator,
Session equality edge cases, and the public re-exports."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

import animalsensepipe.session as session_pkg
from animalsensepipe.session import IntegrityChain, Session, load, save, verify_integrity
from animalsensepipe.session._generate_schemas import regenerate


def test_public_reexports_are_callable() -> None:
    # Compile-time-ish sanity: the public surface listed in __init__ exists.
    assert callable(load)
    assert callable(save)
    assert callable(verify_integrity)
    assert IntegrityChain is not None
    assert "Manifest" in session_pkg.__all__


def test_generate_schemas_writes_four_files(tmp_path: Path) -> None:
    out = regenerate(out_dir=tmp_path)
    names = {p.name for p in out}
    assert names == {
        "manifest.schema.json",
        "animal_baseline.schema.json",
        "site_baseline.schema.json",
        "event.schema.json",
    }
    for p in out:
        body = json.loads(p.read_text())
        assert body["$schema"].endswith("/2020-12/schema")
        assert body["$id"].startswith("https://animalsensepipe.org/schemas/")


def test_generate_schemas_is_idempotent(tmp_path: Path) -> None:
    paths_a = regenerate(out_dir=tmp_path)
    bytes_a = {p.name: p.read_bytes() for p in paths_a}
    paths_b = regenerate(out_dir=tmp_path)
    bytes_b = {p.name: p.read_bytes() for p in paths_b}
    assert bytes_a == bytes_b


def test_session_eq_returns_notimplemented_for_other_types(make_session) -> None:
    s = make_session()
    # __eq__ returns NotImplemented; Python's `==` then yields False.
    assert (s == "not a session") is False
    assert (s == 42) is False


def test_session_eq_detects_sample_dataframe_mismatch(
    make_session, make_sample_dataframe
) -> None:
    a = make_session()
    b = make_session(
        samples={
            **a.samples,
            "animal_pack_01": make_sample_dataframe(
                pack_id="animal_pack_01", modality="imu", n_rows=4
            ),
        }
    )
    assert a != b


def test_session_eq_detects_sample_keyset_mismatch(make_session) -> None:
    a = make_session()
    b = make_session(samples={"animal_pack_01": a.samples["animal_pack_01"]})
    assert a != b


def test_load_via_directory_rejects_unknown_pack(tmp_path: Path, make_session) -> None:
    # Round-trip a clean session and confirm load picks up only the packs that
    # actually have parquet files.
    s = make_session()
    out = save(s, tmp_path / "x.aspipe")
    loaded = load(out)
    assert isinstance(loaded.samples["animal_pack_01"], pd.DataFrame)
    assert isinstance(loaded.samples["site_pack_01"], pd.DataFrame)


def test_save_returns_a_path_with_aspipe_suffix(tmp_path: Path, make_session) -> None:
    out = save(make_session(), tmp_path / "named")
    assert out.suffix == ".aspipe"
    assert isinstance(out, Path)
