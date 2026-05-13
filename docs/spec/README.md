<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Format specifications

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

This directory holds the formal specifications for the file formats that AnimalSensePipe defines. Specs in this directory are the single source of truth: when the format changes, this is what changes.

## Current specifications

- [`aspipe-v0.md`](aspipe-v0.md) — version 0 of the `.aspipe` session archive format. Manifest schema, samples Parquet layout, calibration baselines, event log, and the SHA-256 integrity chain algorithm.

## JSON Schemas

Machine-readable [JSON Schema (Draft 2020-12)](https://json-schema.org/draft/2020-12/json-schema-core) files for the `.aspipe` format live alongside the reference implementation:

- [`manifest.schema.json`](../../python/animalsensepipe/session/schemas/manifest.schema.json)
- [`animal_baseline.schema.json`](../../python/animalsensepipe/session/schemas/animal_baseline.schema.json)
- [`site_baseline.schema.json`](../../python/animalsensepipe/session/schemas/site_baseline.schema.json)
- [`event.schema.json`](../../python/animalsensepipe/session/schemas/event.schema.json)

These files are **derived artifacts**. They are auto-generated from the Pydantic models in [`animalsensepipe/session/format.py`](../../python/animalsensepipe/session/format.py) by:

```bash
python -m animalsensepipe.session._generate_schemas
```

The script is idempotent — running it twice produces no diff. CI runs it and fails if the committed schemas drift from what the models would emit (T008).

## Adding a new spec

Each format gets its own document under this directory. Use `<format>-v<major>.md` as the filename. The spec must include: (1) a one-paragraph overview, (2) a section per file inside the format, (3) field tables with type and required-ness, (4) a versioning policy section that names the stability tier (stable, experimental, internal), and (5) a worked example. Match the voice and tone of [aspipe-v0.md](aspipe-v0.md).

When a spec is published, update this README to link it.
