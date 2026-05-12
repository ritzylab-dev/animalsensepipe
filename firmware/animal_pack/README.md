<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Animal pack — firmware

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

The animal-pack firmware is the application layer that runs on the ESP32-S3 inside the collar or harness pack. It registers the on-board sensor drivers (`asp_sensor_driver_t` implementations from [`../drivers/`](../drivers/)), configures the two-tier time-sync described in [ARCHITECTURE.md §3.2](../../ARCHITECTURE.md), wires the per-sensor ring buffers, and drains them to MQTT (primary) with HTTP fallback. EmbedIQ provides the RTOS abstraction underneath.

## What lives here (eventually)

- The EmbedIQ project manifest pinning the EmbedIQ revision and the ESP-IDF toolchain.
- The application entry point and task topology.
- Wi-Fi / MQTT configuration scaffolding (no credentials checked in).
- A `flash` script wrapping the EmbedIQ build for first-time contributors.

## Forward references — coming in future PRs

- EmbedIQ project files and the ESP-IDF toolchain pinning. Land in T006.
- The application entry point with the v0 sensor set wired up. Lands in T006.
- A reproducible Docker-based build for contributors without an ESP-IDF environment. Land alongside T006 or shortly after.

Build instructions and EmbedIQ project files coming in a future PR.

For the architectural role of the animal pack inside Layer 1, see [ARCHITECTURE.md §3](../../ARCHITECTURE.md).
