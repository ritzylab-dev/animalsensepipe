<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Site pack — hardware

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

The site pack is a fixed installation deployed alongside the animal. It captures the ambient environment — seismic activity, atmospheric pressure, temperature, humidity, magnetic field — and acts as the time anchor for any animal packs participating in the session. The reference design is built around an ESP32-S3 or a Raspberry Pi Zero 2W, an SM-24 geophone driven by an ADS1256 ADC, a BME280 environmental sensor, and an MMC5983MA magnetometer. Target cost is $80–$150 in commodity parts.

## What lives here (eventually)

- Schematics, board files, and gerbers (KiCad) for the v0 reference design.
- Enclosure and mounting files for outdoor deployment (weatherproofing, ground coupling for the geophone).
- Per-sensor wiring notes and grounding diagrams.

## Forward references — coming in future PRs

- `../BOM.md` — bill of materials with vendor links. Lands in T005.
- Schematics and board files. Land alongside the firmware bring-up in T006.
- Reference enclosure and mounting photos. Land with the first reference deployment.

Schematics and build photos coming in a future PR.

For the architectural role of the site pack — particularly as the time anchor for cross-pack alignment — see [ARCHITECTURE.md §3.2](../../ARCHITECTURE.md).
