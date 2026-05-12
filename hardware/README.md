<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Hardware

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

This directory holds the reference hardware for AnimalSensePipe. Two packs are designed and documented in the open: the **animal pack** (worn on collar or harness) and the **site pack** (fixed installation alongside the animal). Both are built from commodity parts with published datasheets; there is no custom silicon and no exotic sensor in either pack.

## Subdirectories

- [`animal_pack/`](animal_pack/) — collar- or harness-worn pack. ESP32-S3, IMU, microphone, optional GPS.
- [`site_pack/`](site_pack/) — fixed installation. ESP32-S3 or Raspberry Pi Zero 2W, geophone, environmental sensors.

## Forward references — coming in future PRs

These artifacts are referenced throughout the project but do not yet live in this directory:

- `BOM.md` — bill of materials in human-readable Markdown form (vendor links, part numbers, expected price ranges). Lands in T005.
- `BOM.csv` — machine-readable bill of materials for downstream tooling. Lands in T005.
- KiCad schematics, board files, and gerbers for each pack. Lands alongside the firmware in T006.
- Build photos and assembly walkthroughs. Lands with the first reference deployment.

For the architectural role of each pack inside the four-layer pipeline, see [ARCHITECTURE.md §2](../ARCHITECTURE.md) and §3.
