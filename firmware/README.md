<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Firmware

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

AnimalSensePipe firmware runs on top of [EmbedIQ](https://embediq.com), Ritzy Lab's open-source AI-first embedded framework. EmbedIQ is an **external dependency** — it provides the RTOS abstraction (FreeRTOS, Zephyr, POSIX), the driver scaffolding, and the tamper-evident event-record substrate that this project inherits. The code in this directory is the AnimalSensePipe application layer that sits on top of that substrate.

## Subdirectories

- [`animal_pack/`](animal_pack/) — application firmware for the animal pack (ESP32-S3 + IMU + mic + optional GPS).
- [`site_pack/`](site_pack/) — application firmware for the site pack (ESP32-S3 / RPi + geophone + environmental sensors).
- [`drivers/`](drivers/) — per-sensor driver implementations behind the `asp_sensor_driver_t` interface defined in [ARCHITECTURE.md §3.1](../ARCHITECTURE.md).

## What lives in each pack subdirectory (eventually)

- An EmbedIQ project manifest pinning the toolchain and the EmbedIQ revision.
- The application entry point: driver registration, time-sync configuration, ring-buffer and egress wiring.
- Per-deployment configuration files (Wi-Fi credentials are out of band).

## Forward references — coming in future PRs

- The EmbedIQ project files and toolchain pinning. Land in T006.
- The first driver implementations (LSM6DSV IMU, ICS-43434 mic, BME280, MMC5983MA, SM-24 + ADS1256). Land in T006 alongside the application layer.
- Build instructions and reproducible-toolchain notes. Land with the first deployment.

For the architectural role of Layer 1 firmware, see [ARCHITECTURE.md §3](../ARCHITECTURE.md).
