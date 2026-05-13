<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Animal pack — hardware

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

The animal pack is worn on a collar or harness and captures the signals that originate from the animal itself: motion, posture, vocalizations, ambient acoustic environment, and (optionally) location.

## Pack envelope

| Property | Value |
|----------|-------|
| Role | Worn on the animal (collar, harness, or vest mount) |
| Target unit cost (required parts only) | $40 – $70 |
| Verified subtotal at 2026-05-12 | **$60.39** (within envelope) |
| Target weight | ≤ 50 g including 1S 1200 mAh LiPo |
| Environmental class | IP54 (with the 3D-printed enclosure; future PR) |
| Power source | Single-cell LiPo, USB-C charge in |
| Wireless | Wi-Fi (primary), BLE (configuration), optional LoRa |

## Per-sensor justification

Each part is named in the BOM with a verified vendor SKU and price. The reason each was chosen — and the architectural role it plays — comes from [`ARCHITECTURE.md §3`](../../ARCHITECTURE.md).

- **MCU — Espressif ESP32-S3-DevKitC-1-N8R8.** EmbedIQ-supported Layer-1 target (`ARCHITECTURE.md §3.5`). The 8 MB PSRAM variant is required so the on-device ring buffer (`§3.4`) can absorb up to ~10 minutes of full-rate samples during network outages.
- **IMU — STMicro LSM6DSV-family (SparkFun SEN-21325 LSM6DSV16X breakout).** 6-axis accel + gyro under the `asp_sensor_driver_t` interface (`§3.1`). Drives motion, posture, and activity sensing.
- **Microphone — TDK InvenSense ICS-43434 (Adafruit 6049).** Digital MEMS mic with I²S output. Vocalization and ambient audio modality.
- **Battery — Adafruit 258 (1200 mAh 1S LiPo).** Sized to give a single-day field deployment at full sample rate plus a comfortable margin.
- **Charger — MCP73831 board (Adafruit 1304).** USB-input LiPo charger, 100/500 mA selectable.
- **Optional GPS — u-blox NEO-M9N (SparkFun GPS-15733 chip-antenna).** Movement-range studies; populated only when the deployment needs absolute position. Adds significant cost (≈ $76); skip if you only need motion.
- **Optional LoRa — HopeRF RFM95W (Adafruit 3072).** Long-range radio for sparse-network field deployments. Default deployment uses Wi-Fi as the primary egress (`§3.4`).
- **Enclosure — 3D-printed collar/harness mount, IP54-rated.** STL file in a future PR; current row is a placeholder.

## Forward references — coming in future PRs

- KiCad schematics and PCB layout for the animal-pack carrier board.
- 3D-printed collar/harness enclosure STL files and a printer profile (PETG / ASA).
- Antenna placement and RF performance notes (Wi-Fi, BLE, optional GPS, optional LoRa).
- Battery-life characterization for the v0 reference firmware.
- Build photos and assembly walkthrough.

Schematics, build photos, and validated assembly instructions are not in this PR.

For the architectural role of the animal pack inside Layer 1, see [`ARCHITECTURE.md §3`](../../ARCHITECTURE.md). For the full bill of materials with verified vendor pricing, see [`../BOM.md`](../BOM.md) and [`../BOM.csv`](../BOM.csv).
