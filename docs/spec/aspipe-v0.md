<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# `.aspipe` v0 — session archive specification

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

This document specifies version 0 of the AnimalSensePipe session archive format, file extension `.aspipe`. It is the canonical artifact published in a research dataset, attached to a paper, or shared with a partner lab. The format is self-describing, reproducible, and tamper-evident.

The Pydantic v2 models in [`animalsensepipe/session/format.py`](../../python/animalsensepipe/session/format.py) are the source of truth for the schema. The four JSON Schema files in [`animalsensepipe/session/schemas/`](../../python/animalsensepipe/session/schemas/) are auto-generated from those models and are committed to the repo for tooling that does not run Python. Re-emit them with:

```bash
python -m animalsensepipe.session._generate_schemas
```

If the schemas change, the generator changes them; if a contributor changes the Pydantic model and forgets to regenerate, CI will catch the diff (T008).

---

## 1 · Overview

A `.aspipe` file is a single-file, **Zstandard-compressed POSIX tar** archive. Decompressing and untarring it yields a single directory tree:

```
session-<uuid>.aspipe/
├── manifest.yaml
├── samples/
│   ├── <pack_id_1>.parquet
│   └── <pack_id_2>.parquet
├── calibration/
│   ├── animal_baseline.json
│   └── site_baseline.json
├── events/
│   └── eventlog.jsonl
└── INTEGRITY
```

The on-disk file extension is `.aspipe`. The MIME type is unregistered; the conventional Content-Type is `application/x-aspipe`.

**Compression** — Zstandard, level 10 by default, configurable via `save(level=…)`. The level affects only file size, not correctness; the integrity chain is computed over the *uncompressed* archive contents.

**Tar flavor** — POSIX ustar. No PAX extensions are required by readers. Filenames inside the tar are POSIX-style (`/` separators) and ASCII-only.

---

## 2 · `manifest.yaml`

The manifest is the first file every reader inspects. It is a YAML 1.1 document mapping the keys defined by the [Manifest](../../python/animalsensepipe/session/schemas/manifest.schema.json) JSON Schema.

### 2.1 · Top-level fields

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `schema_version` | string | yes | Must equal `"aspipe-v0"` for this revision. |
| `session_id` | string (UUID v4) | yes | Identifies this session globally. |
| `session_start` | string (ISO-8601, UTC) | yes | Inclusive lower bound of the session window. |
| `session_end` | string (ISO-8601, UTC) | yes | Must be `>= session_start`. |
| `created_at` | string (ISO-8601, UTC) | yes | When the archive was written. |
| `packs` | list of [PackDescriptor](#22--packdescriptor) | yes | One entry per participating pack. |

Timestamps are nanosecond-precision where the source provides it. A reader that only handles microsecond precision should round to the nearest representable value and document the rounding.

### 2.2 · `PackDescriptor`

A pack is one physical sensing unit. Two roles exist in v0:

- **`animal`** — worn on the animal (collar or harness pack).
- **`site`** — fixed installation alongside the animal.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `pack_id` | string (slug) | yes | `^[a-z0-9_]+$`, ≤ 64 chars. Stable across deployments. |
| `role` | enum (`animal` \| `site`) | yes | Determines which descriptor below is required. |
| `sensors` | list of [SensorDescriptor](#23--sensordescriptor) | yes | Empty list permitted but unusual. |
| `animal_descriptor` | [AnimalDescriptor](#24--animaldescriptor) | required if `role == "animal"` | Must be **absent** for site packs. |
| `site_descriptor` | [SiteDescriptor](#25--sitedescriptor) | required if `role == "site"` | Must be **absent** for animal packs. |

The animal/site descriptor cross-check is enforced at validation time: a site pack with an `animal_descriptor` (or vice versa) is rejected.

### 2.3 · `SensorDescriptor`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `name` | string | yes | Free-form sensor name (`imu`, `mic`, `seismic`, …). |
| `modality` | enum | yes | One of `imu`, `audio`, `gps`, `seismic`, `env`, `magnetic`, `video`. |
| `sample_rate_hz` | float | yes | Strictly positive. |
| `units` | string | yes | Free-form (`m/s^2`, `Pa`, `V`, …). |
| `clock_domain` | string | yes | Free-form (`pack_monotonic`, `site_anchor`, …). |

### 2.4 · `AnimalDescriptor`

| Field | Type | Required |
|-------|------|----------|
| `animal_id` | string | yes |
| `species` | string | yes |
| `age_years` | float | optional |
| `weight_kg` | float | optional |
| `notes` | string | optional |

### 2.5 · `SiteDescriptor`

| Field | Type | Required |
|-------|------|----------|
| `site_id` | string | yes |
| `coordinates` | tuple of two floats `[lat, lon]` | optional |
| `installation_type` | string | yes |

---

## 3 · `samples/<pack_id>.parquet`

One Parquet file per pack, named for that pack's `pack_id`. The file is written with `compression="zstd"` (Parquet-internal compression — independent of the outer Zstandard wrapper).

**Required column** — `t`, of Arrow type `timestamp('ns', tz='UTC')`. Every other column is a sensor field.

**Sensor columns** — named `<pack_id>.<modality>.<field>` where each segment matches `^[a-z0-9_]+$`. Examples:

```
animal_pack_01.imu.acc_x
animal_pack_01.mic.rms
site_pack_01.seismic.z
site_pack_01.env.temperature_c
```

Sensor columns are `float64` in v0. (Integer support is reserved for a future revision where it pays for itself.)

A reader that encounters a column name not matching the regex above must reject the file.

---

## 4 · `calibration/animal_baseline.json` and `site_baseline.json`

Each calibration file is a JSON array (possibly empty) of [AnimalBaseline](../../python/animalsensepipe/session/schemas/animal_baseline.schema.json) or [SiteBaseline](../../python/animalsensepipe/session/schemas/site_baseline.schema.json) objects, sorted by `pack_id` for determinism.

| Field | Type | Required |
|-------|------|----------|
| `pack_id` | string | yes |
| `window_start` | string (ISO-8601, UTC) | yes |
| `window_end` | string (ISO-8601, UTC) | yes — `>= window_start` |
| `metrics` | object — string keys, float values | yes |
| `note` | string | optional |

The `metrics` map is keyed by `"<modality>.<field>_<aggregator>"` — for example `"imu.acc_x_mean"` or `"seismic.z_rms"`. The aggregator is free-form; common ones are `mean`, `std`, `rms`, `p95`. Per the project's first-principles voice, the baseline file does not encode any clinical or forecasting interpretation — it is signal-level only.

A reader that does not recognise a metric key must preserve it round-trip but is free to ignore it for analysis.

---

## 5 · `events/eventlog.jsonl`

A [JSON Lines](https://jsonlines.org/) file: one JSON object per line, no trailing comma, no array wrapper.

Each line is an [Event](../../python/animalsensepipe/session/schemas/event.schema.json):

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `timestamp` | string (ISO-8601, UTC) | yes | When the event occurred. |
| `type` | string | yes | Free-form. Common values: `deployment_start`, `deployment_end`, `calibration`, `sync_violation`, `backpressure`, `anomaly_detected`. |
| `source` | string | optional (default `"sdk"`) | Where the event was emitted: `animal_pack_01`, `ingestion`, `sdk`, … |
| `payload` | object | optional (default `{}`) | Free-form. Keep it small; long blobs belong elsewhere. |

Event log lines are written in the order they were emitted. Strict global time-ordering is **not** required (clock skew across packs makes this hard) — readers that care should sort by `timestamp` themselves.

An empty event log is permitted; the file must still exist (zero or more lines).

---

## 6 · `INTEGRITY`

A plain-text file at the archive root. It mirrors the structure of a Unix `sha256sum` listing with a leading comment block and a trailing chain hash.

### 6.1 · Algorithm

1. Enumerate every file under the archive root **except** `INTEGRITY` itself. Use POSIX-style relative paths (`/` separators).
2. Sort the paths lexicographically.
3. Compute `SHA-256` of each file's bytes.
4. Concatenate the hex digests in the sorted order. Compute `SHA-256` of that concatenation. This is the **chain hash**.

### 6.2 · File grammar

```
# AnimalSensePipe .aspipe integrity manifest v0
# Format: SHA-256 chain over lexicographically sorted file paths
# Schema: aspipe-v0
# Generated: <ISO-8601 timestamp, UTC, second precision>

<sha256 hex>  <relative path>
<sha256 hex>  <relative path>
...

# Chain hash (SHA-256 of concatenated per-file hashes in this listing order):
<sha256 hex>
```

- Lines starting with `#` are comments. Comments above and below the file list are part of the canonical format; readers must tolerate but not require additional comment lines.
- The per-file lines have the form `<64 hex chars><two spaces><relative path>`. The double space matches GNU `sha256sum`.
- The chain hash is the last non-comment, non-empty line in the file.

### 6.3 · Verification semantics

A reader verifies an archive by:

1. Extracting it to a temporary directory.
2. Computing the SHA-256 of every file under the root (excluding `INTEGRITY`).
3. Comparing each computed hash with the corresponding line in `INTEGRITY`.
4. Verifying the chain hash recomputed from the per-file hashes matches the trailing chain hash in `INTEGRITY`.

A failure on any file or on the chain hash is a verification failure. The CLI reports the offending paths individually:

```bash
animalsensepipe trace verify session.aspipe
```

Exit codes:

- **0** — pass.
- **1** — verification failure (tamper, corrupt archive, manifest validation error, or any I/O error inside the archive).
- **2** — the file at `path` does not exist.

---

## 7 · Versioning and stability

This document specifies **v0**. The `schema_version` field's only valid value in this revision is `"aspipe-v0"`.

The Layer 1 driver interface, the `.aspipe` schema, and the `ASPModel` Protocol are the project's stable surfaces (see [ARCHITECTURE.md §8](../../ARCHITECTURE.md)). They are versioned conservatively. A breaking change to the `.aspipe` schema bumps the major version of the format (`aspipe-v0` → `aspipe-v1`); compatible additions go in a minor revision documented in [CHANGELOG.md](../../CHANGELOG.md).

Pre-1.0 SDK releases may emit `aspipe-v0` archives with breaking changes between minors. After SDK 1.0, the schema follows the project's SemVer policy without exception.

---

## 8 · Reference implementation

The reference implementation lives in [`animalsensepipe.session`](../../python/animalsensepipe/session/):

- `format.py` — Pydantic v2 models (the schema source of truth).
- `samples.py` — Parquet read/write and the column-name validator.
- `integrity.py` — the chain algorithm and the `INTEGRITY` file parser.
- `io.py` — `save(session, path)` and `load(path) -> Session`. Wraps zstd + tar + everything above.
- `_generate_schemas.py` — re-emits the four committed JSON Schema files from the Pydantic models.

The CLI surface this PR exposes is `animalsensepipe trace verify <path>`. The companion `animalsensepipe trace report --compliance <scheme> <path>` remains a stub in this revision; it is wired in a future task.

---

## 9 · Worked example

Build a session in Python and verify the round trip:

```python
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pandas as pd

from animalsensepipe.session import (
    AnimalDescriptor, AnimalBaseline, Event,
    Manifest, PackDescriptor, SensorDescriptor,
    Session, SiteBaseline, SiteDescriptor,
    save, load, verify_integrity,
)

now = datetime.now(timezone.utc).replace(microsecond=0)
imu = SensorDescriptor(
    name="imu", modality="imu", sample_rate_hz=100.0,
    units="m/s^2", clock_domain="pack_monotonic",
)
session = Session(
    manifest=Manifest(
        schema_version="aspipe-v0",
        session_id=uuid4(),
        session_start=now,
        session_end=now + timedelta(minutes=5),
        created_at=now + timedelta(minutes=6),
        packs=[
            PackDescriptor(
                pack_id="animal_pack_01", role="animal",
                animal_descriptor=AnimalDescriptor(animal_id="max", species="canis_familiaris"),
                sensors=[imu],
            ),
        ],
    ),
    samples={
        "animal_pack_01": pd.DataFrame({
            "t": pd.date_range(start=now, periods=4, freq="10ms", tz="UTC")
                  .astype("datetime64[ns, UTC]"),
            "animal_pack_01.imu.acc_x": [0.0, 0.001, 0.002, 0.003],
        }),
    },
)
out = save(session, "/tmp/example")          # writes /tmp/example/session-<uuid>.aspipe
back = load(out)
assert back.manifest.session_id == session.manifest.session_id
```

Verify it from the command line:

```bash
animalsensepipe trace verify /tmp/example/session-<uuid>.aspipe
# Integrity: <uuid>
# manifest.yaml                                     <sha256>
# samples/animal_pack_01.parquet                    <sha256>
# events/eventlog.jsonl                             <sha256>
# <chain>                                           <chain sha256>
# OK Chain integrity verified.
```

---

> *Ritesh Anand · ritzylab.com*
