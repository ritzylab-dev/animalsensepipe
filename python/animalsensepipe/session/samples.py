# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Per-pack sample DataFrame io for the .aspipe v0 format.

Samples live in `samples/<pack_id>.parquet` inside the archive. Each frame
has a required `t` column of `pa.timestamp('ns', tz='UTC')` and zero or
more sensor columns named `<pack_id>.<modality>.<field>`, all numeric.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


_SENSOR_COLUMN_RE = re.compile(r"^[a-z0-9_]+\.[a-z0-9_]+\.[a-z0-9_]+$")


def validate_sample_columns(columns: Iterable[str]) -> None:
    """Raise ``ValueError`` if column names do not match the schema.

    Required: a column named ``t``. Every other column must match
    ``<pack_id>.<modality>.<field>`` (lowercase letters, digits, underscore).
    """
    cols = list(columns)
    if "t" not in cols:
        raise ValueError("samples DataFrame must contain a 't' column")
    for col in cols:
        if col == "t":
            continue
        if not _SENSOR_COLUMN_RE.match(col):
            raise ValueError(
                f"invalid sample column name {col!r}; "
                "expected '<pack_id>.<modality>.<field>'"
            )


def write_samples_parquet(df: pd.DataFrame, path: Path) -> Path:
    """Write a samples DataFrame to a parquet file.

    Validates column names first, coerces ``t`` to nanosecond UTC, and writes
    in a deterministic column order (``t`` first, sensor columns sorted).
    """
    validate_sample_columns(df.columns)
    work = df.copy()
    work["t"] = pd.to_datetime(work["t"], utc=True).astype("datetime64[ns, UTC]")
    sensor_cols = sorted(c for c in work.columns if c != "t")
    work = work[["t", *sensor_cols]]

    arrays: list[pa.Array] = [
        pa.array(work["t"], type=pa.timestamp("ns", tz="UTC"))
    ]
    names: list[str] = ["t"]
    for col in sensor_cols:
        arrays.append(pa.array(work[col], type=pa.float64()))
        names.append(col)
    table = pa.Table.from_arrays(arrays, names=names)

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, path, compression="zstd")
    return path


def read_samples_parquet(path: Path) -> pd.DataFrame:
    """Read a samples parquet file back into a DataFrame.

    Restores the ``t`` column as a UTC-aware nanosecond timestamp series.
    """
    table = pq.read_table(Path(path))
    df = table.to_pandas()
    df["t"] = pd.to_datetime(df["t"], utc=True).astype("datetime64[ns, UTC]")
    return df
