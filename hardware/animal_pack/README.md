<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Animal pack — hardware

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

The animal pack is worn on a collar or harness and captures the signals that originate from the animal itself. The reference design is built around an ESP32-S3 application MCU with a LSM6DSV IMU, an ICS-43434 PDM microphone, and an optional u-blox GPS module. Target cost is $40–$70 in commodity parts.

## What lives here (eventually)

- Schematics, board files, and gerbers (KiCad) for the v0 reference design.
- Mechanical files (STEP / STL) for the printed enclosure.
- Build photos and an assembly walkthrough.
- Per-sensor wiring notes for the optional sensors (GPS, EEG header).

## Forward references — coming in future PRs

- `../BOM.md` — bill of materials with vendor links. Lands in T005.
- Schematics and board files. Land alongside the firmware bring-up in T006.
- Reference build photos. Land with the first reference deployment.

Schematics and build photos coming in a future PR.

For the architectural role of the animal pack inside Layer 1, see [ARCHITECTURE.md §3](../../ARCHITECTURE.md).
