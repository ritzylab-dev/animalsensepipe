<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Site pack — firmware

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

The site-pack firmware is the application layer that runs on the ESP32-S3 (or the Raspberry Pi Zero 2W variant) inside the fixed-installation pack. It acts as the **time anchor** for any animal packs participating in the session — broadcasting its monotonic clock on each MQTT message so the animal packs can record their per-message offset and Layer 2 can re-align at ingestion. It also registers the on-board geophone and environmental drivers and drains their samples on the same egress path as the animal pack.

## What lives here (eventually)

- The EmbedIQ project manifest pinning the EmbedIQ revision and the toolchain (ESP-IDF for the ESP32-S3 variant; Yocto or a Debian-based image for the Pi variant).
- The application entry point, the time-anchor broadcast logic, and the task topology.
- Configuration scaffolding for outdoor-deployment specifics (boot-on-power, watchdog, optional solar / battery telemetry).

## Forward references — coming in future PRs

- EmbedIQ project files and toolchain pinning. Land in T006.
- The time-anchor broadcast implementation and the v0 sensor set. Land in T006.
- Reference enclosure mount and grounding notes alongside the hardware files.

Build instructions and EmbedIQ project files coming in a future PR.

For the architectural role of the site pack — particularly as the time anchor — see [ARCHITECTURE.md §3.2](../../ARCHITECTURE.md).
