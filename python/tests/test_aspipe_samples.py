# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Sample parquet tests for the .aspipe v0 format."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from animalsensepipe.session.samples import (
    read_samples_parquet,
    validate_sample_columns,
    write_samples_parquet,
)


def test_samples_write_parquet(tmp_path: Path, make_sample_dataframe) -> None:
    df = make_sample_dataframe(pack_id="animal_pack_01", modality="imu")
    out = tmp_path / "animal_pack_01.parquet"
    write_samples_parquet(df, out)
    assert out.exists()
    back = pd.read_parquet(out)
    assert "t" in back.columns
    sensor_cols = [c for c in back.columns if c != "t"]
    assert all(c.startswith("animal_pack_01.imu.") for c in sensor_cols)


def test_samples_read_parquet_roundtrip(
    tmp_path: Path, make_sample_dataframe
) -> None:
    df = make_sample_dataframe(pack_id="site_pack_01", modality="seismic")
    out = tmp_path / "site_pack_01.parquet"
    write_samples_parquet(df, out)
    back = read_samples_parquet(out)
    assert list(back.columns) == list(df.columns)
    pd.testing.assert_frame_equal(
        back.reset_index(drop=True), df.reset_index(drop=True)
    )


def test_samples_timestamps_preserved(
    tmp_path: Path, make_sample_dataframe
) -> None:
    df = make_sample_dataframe(pack_id="animal_pack_01", modality="imu", n_rows=8)
    out = tmp_path / "animal_pack_01.parquet"
    write_samples_parquet(df, out)
    back = read_samples_parquet(out)
    # Nanosecond precision survives.
    assert back["t"].dtype.unit == "ns"  # type: ignore[attr-defined]
    assert (back["t"].iloc[0] - df["t"].iloc[0]).total_seconds() == 0


def test_samples_schema_validates_column_names(make_sample_dataframe) -> None:
    df = make_sample_dataframe()
    # Valid columns pass.
    validate_sample_columns(df.columns)
    # Adding a malformed column should raise.
    bad = df.assign(garbage=1.0)
    with pytest.raises(ValueError):
        validate_sample_columns(bad.columns)
    # Missing 't' column raises.
    no_t = df.drop(columns=["t"])
    with pytest.raises(ValueError):
        validate_sample_columns(no_t.columns)
