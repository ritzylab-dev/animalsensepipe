<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Notebooks

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

This directory holds the reference Jupyter notebooks for AnimalSensePipe. Each notebook walks an end-to-end path — from a raw `.aspipe` session file to a published result — in a few hundred lines of code at most. The notebooks are intentionally small and well-commented so they double as documentation for the Python SDK.

## Planned notebooks

- `01_anomaly_detection_baseline.ipynb` — the MVP-1 reference experiment. Loads a `.aspipe` file, computes per-animal and per-site baselines, fits the reference isolation-forest model, scores the session, and visualizes the detected anomalies against the external-event timeline. Roughly 200 lines.
- Additional notebooks will land as the platform matures (a sensor-bring-up walkthrough, a per-modality feature-engineering reference, a cohort-fusion example).

## Forward references — coming in future PRs

- `01_anomaly_detection_baseline.ipynb` — lands in T007 alongside the first synthetic `.aspipe` fixture. The first notebook (`01_anomaly_detection_baseline.ipynb`) is coming in a future PR.
- A synthetic data generator that produces a deterministic `.aspipe` file for the notebook to consume without depending on a live deployment. Lands with T007.

For the architectural role of Layer 4 (the model interface the notebook exercises), see [ARCHITECTURE.md §6](../ARCHITECTURE.md).
