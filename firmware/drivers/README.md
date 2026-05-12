<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Sensor drivers — firmware

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

Per-sensor driver implementations live here. Every driver implements the common `asp_sensor_driver_t` interface defined in [ARCHITECTURE.md §3.1](../../ARCHITECTURE.md):

```c
typedef struct {
    int  (*init)(void *cfg);
    int  (*read)(sample_t *out);
    int  (*calibrate)(cal_ctx_t *ctx);
    int  (*shutdown)(void);
    const sensor_meta_t *meta;
} asp_sensor_driver_t;
```

A new sensor is added by implementing the four function pointers and registering a `sensor_meta_t` descriptor that declares its modality, sampling rate, units, and clock domain. The descriptor is the contract; everything above Layer 1 reads the descriptor instead of hard-coding sensor specifics. Drivers may also implement a small set of optional hooks (e.g. drift correction) — see ARCHITECTURE.md §3.3.

## What lives here (eventually)

- Driver implementations for the v0 reference sensor set: LSM6DSV IMU, ICS-43434 PDM microphone, BME280 environmental sensor, MMC5983MA magnetometer, SM-24 geophone via ADS1256 ADC, and the optional u-blox GPS module.
- A driver-conformance test harness that exercises the four function pointers against a mock bus and validates the descriptor.

## Forward references — coming in future PRs

- The v0 reference driver set. Lands in T006.
- The driver-conformance test harness. Lands with or shortly after T006.
- Driver authoring guide for contributors adding new sensors. Lands as `docs/extending.md`.

For the architectural role of the driver layer, see [ARCHITECTURE.md §3.1](../../ARCHITECTURE.md) and §3.3.
