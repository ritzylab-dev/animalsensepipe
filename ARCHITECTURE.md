# AnimalSensePipe — Architecture

**Author:** Ritesh Anand `<dev@ritzylab.com>`
**Project:** Ritzy Lab open-source
**Document status:** Draft v0.1 (2026-05) · subject to revision before MVP-1 launch
**Audience:** technical contributors, partner researchers, anyone evaluating whether to fork

This document describes the technical architecture of AnimalSensePipe. It complements [README.md](README.md) (the front page) and [MVP_PLAN.md](MVP_PLAN.md) (the strategic plan).

Copyright © 2026 Ritesh Anand. Licensed under Apache 2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).

---

## 1 · Design principles

Five principles, in priority order. When they conflict, the higher one wins.

1. **The animal is a sensor, not a subject.** The platform's job is to capture, time-align, and translate signals that originate from biological perception. We treat the animal as an instrument in the loop — designed-around, not designed-upon.
2. **Open formats, open hardware, open firmware.** Anything that produces or carries data is specified in the open. Closed components are confined to optional add-ons.
3. **Field-deployable by default.** Every design choice assumes the deployment is outdoors, partially offline, and built by a non-specialist. If it cannot ship in a $40 collar pack, it does not belong in v0.
4. **Pluggable at every layer.** Sensors, drivers, storage backends, fusion primitives, and ML models are all swap-in interfaces. Nothing in the pipeline assumes a specific sensor mix or model architecture.
5. **Observable by default.** Following EmbedIQ and SensorPipe practice — every layer emits structured events. No instrumentation step is required by the user.

---

## 2 · Layered overview

AnimalSensePipe is a four-layer system. Layer 1 runs on the embedded device (animal pack and site pack); layers 2–4 run on a host computer or server. Every layer has a defined input contract, output contract, and extension point.

```
                  ┌─────────────────────────────────────────────┐
                  │  L4 · ML Interface                          │
                  │  reference model · plug-in interface        │
                  │  multi-modal time-series anomaly detection  │
                  └────────────────────▲────────────────────────┘
                                       │  validated, fused dataframe
                  ┌────────────────────┴────────────────────────┐
                  │  L3 · Calibration & Fusion (Python)         │
                  │  per-animal baseline · per-site baseline    │
                  │  time-alignment · multi-modal dataframe     │
                  └────────────────────▲────────────────────────┘
                                       │  time-aligned streams (.aspipe)
                  ┌────────────────────┴────────────────────────┐
                  │  L2 · Ingestion Service                     │
                  │  MQTT / HTTP intake · session tagging       │
                  │  time-series DB write · backpressure        │
                  └────────────────────▲────────────────────────┘
                                       │  per-sensor messages (MQTT/HTTP)
       ┌───────────────────────────────┴───────────────────────────────┐
       │  L1 · Firmware on EmbedIQ                                     │
       │  driver abstraction · hardware time-sync · on-device cal      │
       │  ring-buffer · egress with backpressure                       │
       └───────▲──────────────────────────────────────────────▲────────┘
               │                                              │
        ┌──────┴───────┐                              ┌───────┴──────┐
        │ Animal pack  │                              │  Site pack    │
        │ collar/harness│                             │  fixed install│
        │ IMU·mic·GPS  │                              │  geophone·env │
        └──────────────┘                              └───────────────┘
```

Each layer is described in detail in the following sections.

---

## 3 · Layer 1 — Firmware (on-device)

The firmware layer runs on the animal pack and the site pack. It is built on [EmbedIQ](https://embediq.com), Ritzy Lab's open-source AI-first embedded framework, which provides the RTOS abstraction (FreeRTOS / Zephyr / POSIX), driver scaffolding, and event-record substrate.

### 3.1 · Sensor driver abstraction

Every sensor is implemented behind a common driver interface:

```c
typedef struct {
    int  (*init)(void *cfg);
    int  (*read)(sample_t *out);
    int  (*calibrate)(cal_ctx_t *ctx);
    int  (*shutdown)(void);
    const sensor_meta_t *meta;
} asp_sensor_driver_t;
```

A new sensor is added by implementing the four function pointers and registering a `sensor_meta_t` descriptor that declares its modality, sampling rate, units, and clock domain. The pipeline learns the sensor's behavior from the descriptor — there is no per-sensor code anywhere above Layer 1.

### 3.2 · Hardware time-sync

Multi-modal sensing only works if the modalities are time-aligned to a known precision. AnimalSensePipe uses a **two-tier time-sync strategy**:

- **Within a pack:** all sensors share the MCU's hardware timer. Sample timestamps are captured at the moment of read using the same monotonic clock. Drift between sensors within a pack is bounded by the MCU clock-skew, typically < 1 ms over 24 hours.
- **Across packs (animal ↔ site):** the site pack acts as a time anchor and broadcasts its monotonic timestamp on each MQTT message. The animal pack records the offset between its local clock and the site clock on every successful round-trip and stores the offset alongside its samples. Re-alignment to the site clock happens at ingestion (Layer 2).

For deployments without an always-on site pack, NTP sync over Wi-Fi is the fallback. GPS PPS is supported on the animal pack if the optional GPS module is populated.

### 3.3 · On-device calibration

Every sensor maintains a rolling baseline in firmware. The baseline is computed using a short calibration window at startup and updated incrementally during operation. Drift correction (thermal, supply-voltage, time-since-startup) is applied at the driver layer before samples leave the device.

For sensors with a known datasheet calibration curve (e.g. BME280), the curve is applied at the driver layer; for sensors without (e.g. raw geophone voltage), the device emits the raw reading and Layer 3 handles calibration.

### 3.4 · Ring-buffer and egress

Samples are written into a per-sensor ring buffer in SRAM. A separate task drains the buffers and emits packetized messages over Wi-Fi (primary), BLE (configuration only), or LoRa (optional, low-rate). The egress protocol is MQTT with QoS 1 by default and an HTTP fallback for environments without an MQTT broker.

If the network is down, the ring buffer absorbs up to ~10 minutes of full-rate data before it must be drained to flash (FATFS / LittleFS). When the network returns, the firmware replays the cached samples with original timestamps preserved.

### 3.5 · Why EmbedIQ

EmbedIQ provides the substrate that lets the same firmware code run on FreeRTOS, Zephyr, and POSIX targets. This matters because the same animal-pack image must be able to run on an ESP32-S3 today and a Linux-based pack tomorrow, without rewriting the application layer. EmbedIQ also provides the tamper-evident event-record framework that AnimalSensePipe inherits — every sensor read, every calibration update, and every backpressure event is recorded with a SHA-256 chain hash, mirroring the SensorPipe approach.

---

## 4 · Layer 2 — Ingestion service

The ingestion service receives MQTT or HTTP streams from one or more deployments, validates each message against the sensor descriptor schema, applies the site-clock time alignment from Section 3.2, and writes the validated samples into a time-series database.

### 4.1 · Storage backends

Two backends are supported in v0:

- **InfluxDB 2.x** (default) — for users who want a turnkey Docker-compose deployment.
- **TimescaleDB** — for users who prefer the Postgres ecosystem or have an existing Postgres deployment.

The backend is swappable through a `StorageBackend` interface in the ingestion service. Adding a new backend (DuckDB, Parquet-on-S3, ClickHouse) is a Python class implementing four methods: `connect`, `write_session`, `query_session`, and `close`.

### 4.2 · Session model

Every deployment maps to a **session**. A session is the unit of analysis throughout the pipeline and has:

- a session ID (UUID)
- a start and end timestamp
- a list of participating packs (animal pack(s) and site pack(s))
- an animal descriptor (ID, species, age, weight, role) for each animal pack
- a site descriptor (location, coordinates, soil/structure type) for each site pack
- a set of sensor descriptors inherited from Layer 1
- a stream of time-aligned samples

Sessions are immutable once closed. Re-analysis re-reads the same session; never the underlying database.

### 4.3 · The `.aspipe` session file

For portability and reproducibility, every closed session is also exportable as a single-file `.aspipe` archive. The archive is a Zstandard-compressed tar containing:

```
session-<uuid>.aspipe/
├── manifest.yaml          # session metadata, pack list, sensor descriptors
├── samples/
│   ├── animal_pack_01.parquet
│   ├── site_pack_01.parquet
│   └── ...
├── calibration/
│   ├── animal_baseline.json
│   └── site_baseline.json
├── events/
│   └── eventlog.jsonl     # structured events (EmbedIQ format)
└── INTEGRITY              # SHA-256 chain hash of all files above
```

A `.aspipe` file is the canonical artifact published in a research dataset, attached to a paper, or shared with a partner lab. The file is self-describing and reproducible. The integrity file lets a reader verify nothing has been altered since export.

---

## 5 · Layer 3 — Calibration & fusion (Python SDK)

The Python SDK (package name: `animalsensepipe`) loads a session and exposes the multi-modal data as a unified DataFrame for downstream analysis.

### 5.1 · Per-animal baseline learning

For each animal pack in a session, the SDK computes a behavior baseline — typically a multi-dimensional profile of motion, posture, and acoustic activity in a known-quiet window. The baseline window is configurable (default: first 72 hours of the deployment, excluding any flagged disturbance events).

Baseline computation is separated from anomaly detection. The baseline is published as a first-class artifact in the `.aspipe` file. Researchers can publish baselines independently of their detection models.

### 5.2 · Per-site baseline

The same pattern applies to the site pack. The site baseline captures the ambient seismic, acoustic, thermal, and magnetic environment under normal conditions. Anomalies in animal behavior are correlated against the site baseline so that obvious external-event explanations (a thunderstorm, a passing truck) are surfaced rather than hidden.

### 5.3 · Time-alignment

The SDK performs second-stage time-alignment across packs using the per-message site-clock offsets recorded in Layer 1. Output sample timestamps are guaranteed monotonic and aligned to within the documented precision of the deployment (typically 1–10 ms).

### 5.4 · Multi-modal DataFrame

The fused output is a single `pandas.DataFrame` (or Polars frame, optionally) with columns prefixed by pack ID. Example:

```python
import animalsensepipe as asp

session = asp.load("session-20260511.aspipe")
df = session.fused(resample="100ms")
df.columns
# ['t',
#  'animal_pack_01.imu.acc_x', 'animal_pack_01.imu.acc_y', ...,
#  'animal_pack_01.mic.rms',
#  'site_pack_01.seismic.z',
#  'site_pack_01.bme.temperature', ...]
```

`resample` is optional. Without it, each modality keeps its native sampling rate and the DataFrame is sparse.

### 5.5 · Fusion primitives

A small set of fusion primitives is provided. Each is a pure function from DataFrame to DataFrame and can be composed:

- `align(df, on="t", method="nearest|interpolate")`
- `windowed(df, length="60s", stride="1s")`
- `correlate(df, signal_a, signal_b, lag_range="±5s")`
- `tag_external(df, source="usgs|noaa", radius_km=50)` — annotates samples with verified external events
- `flag_movement(df, animal_pack, threshold="auto")`
- `chunk_by_session_segment(df, segments)`

The primitives are not the only way to fuse the data — they are a starting kit. Researchers are expected to write their own.

---

## 6 · Layer 4 — ML interface

The ML interface is the thinnest layer in the system. It exists to make sure researchers can swap in their own models without touching the pipeline.

### 6.1 · The plug-in contract

```python
class ASPModel(Protocol):
    def fit(self, df: pd.DataFrame, baseline: Baseline) -> "ASPModel": ...
    def score(self, df: pd.DataFrame) -> pd.DataFrame: ...
    def explain(self, sample_idx: int) -> dict: ...
```

`fit` is called once per session (or once per cohort, if cross-session training is used). `score` produces a per-sample anomaly score (or per-window, depending on the model). `explain` is optional but recommended — it returns the model's feature-attribution for a given sample, used by the reference notebooks for visualization.

### 6.2 · Reference model — multi-modal anomaly detection

The MVP-1 reference model is a simple but defensible choice: an isolation-forest-on-windowed-features model with per-modality feature engineering. It is intentionally a baseline, not a research result. Its job is to demonstrate the plug-in contract and provide a comparison floor for community contributions.

The reference notebook lives at `notebooks/01_anomaly_detection_baseline.ipynb` and walks from a raw `.aspipe` file to event detection in roughly 200 lines of code.

### 6.3 · External event correlation

After anomaly scoring, the pipeline can optionally cross-reference detected anomalies against external data sources — USGS earthquake catalog, NOAA weather, AQI feeds, the user's own log. Correlation is non-causal and explicitly documented: detection happens first, correlation is computed afterward, and the reference experiment never trains on correlated labels.

---

## 7 · Repository layout

```
animalsensepipe/
├── README.md
├── LICENSE                       # Apache 2.0
├── NOTICE
├── ARCHITECTURE.md               # this document
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── ROADMAP.md
├── MVP_PLAN.md                   # strategic context (existing)
├── hardware/
│   ├── BOM.md                    # bill of materials (human-readable)
│   ├── BOM.csv                   # bill of materials (machine-readable)
│   ├── animal_pack/              # schematics, KiCad files, build photos
│   └── site_pack/                # same, for the site pack
├── firmware/
│   ├── animal_pack/              # EmbedIQ firmware for animal pack
│   ├── site_pack/                # EmbedIQ firmware for site pack
│   └── drivers/                  # per-sensor driver implementations
├── python/
│   └── animalsensepipe/          # Python SDK (importable package)
│       ├── ingest/               # Layer 2
│       ├── calibration/          # Layer 3 baselines
│       ├── fusion/               # Layer 3 primitives
│       ├── ml/                   # Layer 4 contract + reference model
│       ├── session/              # .aspipe read/write
│       └── cli.py                # `animalsensepipe ...` entry point
├── notebooks/
│   └── 01_anomaly_detection_baseline.ipynb
├── docs/
│   ├── quickstart.md
│   ├── building_the_animal_pack.md
│   ├── building_the_site_pack.md
│   ├── deploying.md
│   └── extending.md              # how to add a new sensor / model / backend
└── .github/
    ├── ISSUE_TEMPLATE/
    └── PULL_REQUEST_TEMPLATE.md
```

---

## 8 · Versioning and stability

AnimalSensePipe follows SemVer for the Python SDK, the firmware build artifacts, and the `.aspipe` file format. Pre-1.0 releases (the MVP-1 / MVP-2 timeframe) make no compatibility promises across minor versions, but every breaking change is documented in `CHANGELOG.md` and accompanied by a one-version deprecation path where possible.

Layer 1 driver interface, the `.aspipe` schema, and the `ASPModel` Protocol are the **stable surfaces** — they will be versioned conservatively and changed with as much advance notice as practical.

---

## 9 · What is explicitly out of scope (for now)

- **Invasive BCI on animals.** The optional EEG header in the animal pack is intentionally a *header*, not a populated component. We do not build, sell, or distribute invasive electrodes. The footprint is reserved for future research collaborations that have their own ethics approval.
- **Diagnostic claims.** Nothing in the platform produces a diagnosis. Outputs are signal-level. Any disease, danger, or forecasting claim is the responsibility of the downstream researcher and their regulatory pathway.
- **Closed cloud lock-in.** No proprietary cloud component is required for any documented workflow. An optional hosted analytics tier may exist in V4, but the local-only deployment will always work end-to-end.

---

## 10 · Open questions

These are issues the architecture has not yet committed on. They are tracked in the issue tracker with the `architecture-decision` label.

- Should the wire protocol be MQTT or a binary-framed alternative (CBOR over TCP)? MQTT is the v0 default for ubiquity; the question is whether the latency and overhead are acceptable for higher-rate modalities.
- Should the calibration layer expose per-animal baselines as a versioned model (analogous to a Hugging Face Hub model card)? This would let researchers publish baselines independently of their detection models.
- Should there be a first-class concept of a *cohort* — a group of animals sharing a baseline — or should that be a downstream construct?
- How aggressive should the on-device data reduction be? Full-rate raw streaming is the v0 default; future versions may push more processing to the device.

Contributors are invited to weigh in on any of these.

---

## 11 · Related documents

- [README.md](README.md) — front page and quickstart
- [MVP_PLAN.md](MVP_PLAN.md) — strategic plan and partner outreach
- [ROADMAP.md](ROADMAP.md) — Now / Next / Later
- [CONTRIBUTING.md](CONTRIBUTING.md) — how to contribute
- [EmbedIQ ARCHITECTURE.md](https://github.com/ritzylab-dev/embediq) — the substrate this is built on
- [SensorPipe spec](https://github.com/ritzylab-dev/sensorpipe) — sibling project, shares the event-record format

---

> *Ritesh Anand · ritzylab.com · 2026*
