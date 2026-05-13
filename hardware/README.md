<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Hardware

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

This directory holds the reference hardware for AnimalSensePipe. Two packs are designed and documented in the open: the **animal pack** (worn on collar or harness) and the **site pack** (fixed installation alongside the animal). Both are built from commodity parts with published datasheets; there is no custom silicon and no exotic sensor in either pack. The architectural role of each pack — what it senses, how it time-aligns with the other, what the firmware on it does — is documented in [`ARCHITECTURE.md §3`](../ARCHITECTURE.md).

## What lives here

- [`BOM.md`](BOM.md) — human-readable bill of materials. Sections per pack with vendor, SKU, unit price, datasheet URL, optional/required flag, and notes. Includes per-pack subtotals and a verification date.
- [`BOM.csv`](BOM.csv) — machine-readable equivalent. RFC 4180-conformant. One row per line item. Same columns as `BOM.md`.
- [`animal_pack/`](animal_pack/) — animal-worn pack overview, per-sensor justification, and forward references.
- [`site_pack/`](site_pack/) — site-pack overview, environmental and power profile, and forward references.

## In scope for this PR (T004)

- The bill of materials in human-readable and machine-readable form.
- Vendor sourcing for every required part with verified prices and datasheet links.
- Per-pack subtotals and an honest verification of the totals against the README's reference-kit cost envelope.

## Out of scope (future PRs)

- Schematic diagrams (KiCad).
- PCB layouts and gerbers.
- 3D-printed collar/harness enclosure STL files and printer profile.
- Weatherproof site-pack enclosure mounting brackets and antenna feedthroughs.
- Build photos and step-by-step assembly walkthroughs.
- A CSV schema validator in CI (planned for T007).

These all require a validated physical prototype build, which is a future task.

## Architectural context

For why each part was chosen — why a 4.5 Hz coil geophone for the site pack, why a 6-axis IMU rather than a 9-axis, why the optional GPS lives on the animal pack rather than the site pack — see [`ARCHITECTURE.md §3`](../ARCHITECTURE.md). For the strategic context of the BOM (cost envelope, supply chain assumptions), see [`MVP_PLAN.md §4.3`](../MVP_PLAN.md).
