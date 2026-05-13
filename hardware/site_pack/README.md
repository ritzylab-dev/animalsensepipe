<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Site pack — hardware

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

The site pack is a fixed installation deployed alongside the animal: building wall, ground stake, fence post, or barn loft. It captures the ambient environment — seismic activity, atmospheric pressure, temperature, humidity, magnetic field — and acts as the **time anchor** for any animal packs participating in the session ([`ARCHITECTURE.md §3.2`](../../ARCHITECTURE.md)).

## Pack envelope

| Property | Value |
|----------|-------|
| Role | Fixed installation alongside the animal |
| Target unit cost (required parts only) | **$180 – $250** (updated this PR; original `$80 – $150`) |
| Verified subtotal at 2026-05-12 | **$232.44** (within updated envelope) |
| Environmental class | IP66 / IP68 with the Hammond 1554T2GY enclosure |
| Power profile | 5 V wall (2.5 A) + USB power-bank failover; optional 10 W solar for off-grid |
| Wireless | Wi-Fi (primary) |

The original `$80 – $150` envelope in the README was authored before any vendor lookup. Verified pricing at major US distributors places the floor at roughly $180; the SM-24 geophone alone consumes ~$70 of that. The README's reference-kit table is updated in this same PR to reflect the verified envelope. See [`../BOM.md`](../BOM.md) for the per-part breakdown and the rationale.

## Per-sensor justification

Each part is named in the BOM with a verified vendor SKU and price. The reason each was chosen — and the architectural role it plays — comes from [`ARCHITECTURE.md §3`](../../ARCHITECTURE.md).

- **MCU — Espressif ESP32-S3-DevKitC-1-N8R8.** Same Layer-1 target as the animal pack, for driver-code reuse and the same EmbedIQ substrate (`§3.5`). The site pack is also where the time-anchor broadcast originates (`§3.2`).
- **Geophone — I/O Sensor Nederland SM-24.** 4.5 Hz coil geophone, 28.8 V/m/s sensitivity. Low cost-per-channel relative to a Raspberry Shake; well-characterised for the seismic modality. Drives the site pack's Layer-1 seismic stream.
- **ADC — Texas Instruments ADS1256IDBR.** 24-bit Σ-Δ ADC; raw IC. Translates the geophone's microvolt-class output into a clean digital sample stream. Integrated on the project's custom PCB (future PR).
- **Environment — Bosch BME280 (Adafruit 2652).** Combined pressure, temperature, humidity sensor over I²C (STEMMA QT). Ambient context for behavioral correlations (storm, rapid pressure change, etc.).
- **Magnetometer — MEMSIC MMC5983MA (SparkFun SEN-19921).** 3-axis high-resolution magnetometer. Reserved for the optional electromagnetic-precursor research angle described in `MVP_PLAN.md §4.3`. Required so that researchers who want to study EM precursors have the data; ignorable for those who do not.
- **Measurement microphone — TDK InvenSense ICS-43434 (Adafruit 6049).** Digital MEMS mic. Documented substitution from the ICS-40730 (no first-tier breakout exists). Same family, suitable for ambient acoustic baseline.
- **Optional compute — Raspberry Pi Zero 2 W.** Higher-compute alternative to the ESP32-S3 for sites running the Python SDK locally (Layer 2 ingestion, optional Layer 3 fusion).
- **Optional camera — Raspberry Pi Camera Module 3 (Adafruit 5657).** Behavior video. Requires the RPi gateway variant.
- **Power.** 5 V 2.5 A wall adapter (Adafruit 1995) with a 10 000 mAh USB battery pack (Adafruit 1566) for failover during brief outages. The optional 10 W solar panel + charge controller is for off-grid sites.
- **Enclosure — Hammond 1554T2GY (DigiKey HM3486-ND).** Polycarbonate, IP66/IP68, 180 × 120 × 90 mm. Exceeds the project's IP65 minimum; UV-stabilized for outdoor mounting.

## Forward references — coming in future PRs

- KiCad schematics and PCB layout for the site-pack carrier board (which integrates the ADS1256 and the geophone front-end).
- Mounting brackets and antenna feedthrough designs for outdoor deployment.
- Site-pack assembly walkthrough with photos.
- Geophone ground-coupling notes (insulating disc, soil-stake adapter).
- 10 W solar SKU selection once a first-tier distributor packages the panel + controller.

Schematics, build photos, and validated assembly instructions are not in this PR.

For the architectural role of the site pack — particularly as the time anchor — see [`ARCHITECTURE.md §3.2`](../../ARCHITECTURE.md). For the full bill of materials with verified vendor pricing, see [`../BOM.md`](../BOM.md) and [`../BOM.csv`](../BOM.csv).
