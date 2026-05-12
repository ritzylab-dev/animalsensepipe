<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Roadmap

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

---

## What this document is

This is a directional roadmap, not a release schedule. Dates are deliberately omitted in favor of milestone-based phases. The unit of progress is "a thing the platform can do in the field" — not a calendar quarter. When a milestone moves, this file moves with it; when a milestone slips, the milestone slips, not the truth.

For strategic background and partner outreach, see [MVP_PLAN.md](MVP_PLAN.md). For technical structure of each layer, see [ARCHITECTURE.md](ARCHITECTURE.md). For what has actually shipped, see [CHANGELOG.md](CHANGELOG.md).

---

## Now — MVP-1

The first milestone is "one animal pack, one site pack, one anomaly-detection notebook, one academic partner, one reference experiment, end-to-end." It is small on purpose. The point is to prove the loop, not to ship breadth.

- **Behavior pipeline on EmbedIQ** — Layer 1 firmware running on ESP32-S3 animal pack and site pack, on top of EmbedIQ. Sensor driver abstraction, hardware time-sync, ring-buffer with MQTT/HTTP egress. `[not started]`
- **Python SDK** — Layer 2 ingestion service, Layer 3 calibration and fusion primitives, Layer 4 ML interface. CLI surface and `.aspipe` session file. `[in progress]` — package scaffold and CLI stubs landed in T002; substance lands across T004–T007.
- **Anomaly-detection reference notebook** — `notebooks/01_anomaly_detection_baseline.ipynb`. Isolation-forest-on-windowed-features model, end-to-end from a raw `.aspipe` file to event detection. Intentionally a baseline, not a research result. `[not started]`
- **One academic partner** — a research group running a reference deployment on their own animals and publishing the resulting `.aspipe` file back to the project. `[not started]`
- **One reference experiment** — a published write-up of the partner deployment with raw data, baselines, model card, and a reproducibility checklist. `[not started]`

---

## Next — MVP-2

The second milestone broadens the sensor surface and adds a second reference application. Hardware first; software follows the hardware.

- **VOC chemical array** — BME688 and SGP41 on the animal pack. Per-sensor drivers behind the `asp_sensor_driver_t` interface. Per-animal VOC baseline as a first-class artifact in `.aspipe`.
- **PPG heart-rate and skin-temperature wearable** — a clip-on PPG board for the animal pack with on-device baseline learning. Pulse-rate variability surfaced as a derived signal in the fused DataFrame.
- **Optional EEG header** — a header on the animal pack PCB, not a populated component. Reserved for future research collaborations with their own ethics approval. No invasive electrodes are designed, sold, or distributed by the project.
- **Second reference application** — either a conservation deployment (free-ranging wildlife on a partner reserve) or a veterinary deployment (companion-animal cohort with a partner clinic). The choice depends on which partnership matures first.

---

## Later — V3+

Directional and intentionally fuzzy. These shape design decisions today (so we do not paint ourselves into a corner) but no commitment is being made on when they ship.

- **Multi-animal architecture** — first-class support for cohorts, including insect cohorts. The data model already has a session-with-multiple-packs concept; the cohort concept extends that to baselines and models.
- **Pre-trained model zoo** — a hub of published `ASPModel` implementations with model cards, per-species priors, and reproducible training scripts. Hosting is undecided; the contract is decided.
- **Optional hosted analytics tier** — a paid managed-cloud option for groups that do not want to run their own ingestion service or Python environment. Local-only deployment remains fully supported end-to-end at every release.
- **Cross-deployment dataset corpus** — an opt-in mechanism for participating deployments to contribute `.aspipe` files to a shared, citable corpus. Privacy, consent, and ethics framing must lead the design here, not follow it.

---

## How the roadmap is updated

When a milestone moves, this file moves with it. PRs that materially advance a roadmap item include a one-line update to the relevant section of this document — usually flipping `[not started]` to `[in progress]` or `[in progress]` to `[done]`, plus a sentence on what changed. Roadmap edits do not need to be a standalone PR; bundle them with the work that earned the move.

When the platform learns something that invalidates an entry — a sensor that does not work as the datasheet promised, a partner deployment that surfaces a different priority — the entry is rewritten, not silently dropped. The history lives in `git log`.

---

## Cross-references

- [MVP_PLAN.md](MVP_PLAN.md) — strategic context, partner outreach, the "why" behind the Now column.
- [ARCHITECTURE.md](ARCHITECTURE.md) — the four-layer technical structure each milestone has to satisfy.
- [CHANGELOG.md](CHANGELOG.md) — the record of what has actually shipped, version by version.
- [CONTRIBUTING.md](CONTRIBUTING.md) — how to pick up a roadmap item and turn it into a PR.

---

> *Ritesh Anand · ritzylab.com*
