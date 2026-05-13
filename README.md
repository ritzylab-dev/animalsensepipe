# AnimalSensePipe

**Open sensor pipeline for animal-augmented sensing.**

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-E5A523.svg)](LICENSE)
[![Status: pre-MVP](https://img.shields.io/badge/status-pre--MVP-10303B)](ROADMAP.md)
[![Built on: EmbedIQ](https://img.shields.io/badge/built_on-EmbedIQ-36BBDE)](https://embediq.com)
[![Sibling: SensorPipe](https://img.shields.io/badge/sibling-SensorPipe-5A7389)](https://github.com/ritzylab-dev/sensorpipe)

AnimalSensePipe is an open-source, field-deployable, multi-modal sensor pipeline framework for animal-augmented environmental and biological sensing. Hardware reference designs, firmware on [EmbedIQ](https://embediq.com), Python SDK, and a pluggable ML interface — fork it, deploy it, extend it.

> **Author:** Ritesh Anand · **Project:** Ritzy Lab · **License:** Apache 2.0 · **Web:** [animalsensepipe.org](https://animalsensepipe.org)

---

## Why this exists

In 2017, the original premise was simple: **human breath carries chemical fingerprints of nearly every disease forming inside us.** If we could read that signal, we could catch disease years earlier. The only breath sensor on the market at the time was the alcohol breathalyzer. No sensor, no project. The idea died.

What was missed back then: **nature had already solved the sensor half.** Dogs smell cancer, seizures, hypoglycemia. Cockroaches and locusts respond to specific volatiles. Elephants pick up tremors before earthquakes. The "sensor" wasn't missing — it just wasn't made of silicon. The real gap was a way to read what the animal already knew.

With modern AI, that piece finally exists.

AnimalSensePipe is the open infrastructure layer between the biological sensor and the digital model. It turns animal-augmented sensing into reusable, shareable, reproducible data.

---

## What we are — and what we are not

**We are** the open infrastructure that lets researchers, conservationists, veterinarians, and curious builders study animal-augmented sensing rigorously — with shared hardware, shared firmware, shared data formats, and reproducible experiments.

**We are not** a disease-screening product. We are not promising disaster prediction. We are not competing with closed clinical players. We are not claiming animals predict earthquakes.

We claim only that the platform works — and that the open questions in this field will be answered by shared, open, rigorous tooling. That is what this is.

---

## Quick start

> The reference deployment costs about $120 in off-the-shelf parts and runs on a pet, farm animal, or fixed field site. See [hardware/BOM.md](hardware/) for the full bill of materials.

```bash
# 1. Clone the repo
git clone https://github.com/ritzylab-dev/animalsensepipe.git
cd animalsensepipe

# 2. Install the Python SDK (editable install for development)
pip install -e python/

# 3. Flash the firmware to your animal pack and site pack
animalsensepipe init --kit collar-v0

# 4. Start a deployment session
animalsensepipe deploy --location home --animal max

# 5. Run the reference anomaly-detection notebook
jupyter notebook notebooks/01_anomaly_detection_baseline.ipynb
```

Each command is documented in [docs/](docs/). Hardware build steps with photos live in [hardware/](hardware/). Firmware build instructions live in [firmware/](firmware/).

---

## Architecture in 30 seconds

Four layers. EmbedIQ on the device, Python on the host. Every layer is pluggable.

```
┌─────────────────────────────────────────────────────────────────┐
│  L4 · ML interface         plug-in models · anomaly · custom    │
├─────────────────────────────────────────────────────────────────┤
│  L3 · Calibration & fusion baselines · time-align · dataframes  │
├─────────────────────────────────────────────────────────────────┤
│  L2 · Ingestion service    streams → time-series DB · sessions  │
├─────────────────────────────────────────────────────────────────┤
│  L1 · Firmware (EmbedIQ)   drivers · time-sync · egress         │
└─────────────────────────────────────────────────────────────────┘
        ▲                                                     ▲
   animal pack                                            site pack
   (collar/harness)                                       (fixed install)
```

Full technical detail: **[ARCHITECTURE.md](ARCHITECTURE.md)**

---

## Reference kit

Two packs, both buildable from commodity parts. No custom silicon, no exotic sensors. Every part has a known supply chain and a published datasheet.

| Pack | Purpose | Cost target | Core parts |
|------|---------|-------------|------------|
| **Animal pack** | Worn on collar or harness | $40 – $70 | ESP32-S3 · LSM6DSV IMU · ICS-43434 mic · optional u-blox GPS |
| **Site pack** | Fixed installation alongside the animal | $180 – $250 | ESP32-S3 / RPi Zero 2W · SM-24 geophone + ADS1256 ADC · BME280 · MMC5983MA |

Full BOM with vendor links: [hardware/BOM.md](hardware/) — *(coming online over the next two weeks)*

---

## Contributing

Whether you build PCBs, write firmware, train models, run a deployment, or want to help without writing code yet — there is a clear entry point and a `good-first-issue` tag for each. See [CONTRIBUTING.md](CONTRIBUTING.md).

| Path | Who it's for | Where to start |
|------|--------------|---------------|
| **Build hardware** | PCBs, 3D printing, sensor selection | `good-first-issue · hardware` |
| **Write firmware** | Embedded C / Rust on ESP32, EmbedIQ contributors | `good-first-issue · firmware` |
| **Train models** | ML students and researchers | `good-first-issue · ml` |
| **Run a deployment** | Anyone with a pet, farm, or field site | `good-first-issue · field` |
| **Document & translate** | Writers, designers, community-builders | `good-first-issue · docs` |

The most valuable contribution at this stage is a real-world deployment.

---

## Roadmap

See [ROADMAP.md](ROADMAP.md) for full detail. In short:

- **Now** — MVP-1: behavior pipeline on EmbedIQ, Python SDK, anomaly-detection reference notebook, one academic partner, one reference experiment.
- **Next** — MVP-2: VOC chemical array (BME688 / SGP41), PPG heart-rate / temperature wearable, optional EEG header, second reference application (conservation or veterinary).
- **Later** — multi-animal architecture (insect cohorts), pre-trained model zoo, optional hosted analytics tier, cross-deployment dataset corpus.

---

## Sibling projects

AnimalSensePipe is part of the Ritzy Lab family. Same architectural DNA, same Apache 2.0 license, same first-principles approach.

- **[EmbedIQ](https://embediq.com)** — the AI-first open-source firmware and gateway framework that AnimalSensePipe runs on. FreeRTOS, Zephyr, POSIX. Tamper-evident event records on every target.
- **[SensorPipe](https://github.com/ritzylab-dev/sensorpipe)** — Ritzy Lab's industrial sensor-pipeline framework. SensorPipe demonstrates EmbedIQ's industrial relevance; AnimalSensePipe demonstrates its scientific and humanitarian breadth.

---

## Animal welfare and ethical framing

Reference deployments are non-invasive — collar-worn or site-fixed — and follow established field-research protocols. The optional EEG header in MVP-2 is a header, not a populated component, to leave room for future research while keeping the v0 kit clear of any invasive-BCI patent territory.

Every deployment is expected to comply with the relevant institutional and regional animal-research and welfare standards. The platform is designed to *enable* careful research, not to encourage shortcuts around it.

---

## License and attribution

- **License:** Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
- **Copyright:** © 2026 Ritesh Anand.
- **Author and maintainer:** Ritesh Anand `<dev@ritzylab.com>`.
- **Parent project:** Ritzy Lab (`https://ritzylab.com`).

You can use, modify, and redistribute this software (and the reference hardware designs) freely — for research, commercial use, or both. Attribution required per Apache 2.0 §4. No patent surprises.

---

## Contact

- **Web:** [animalsensepipe.org](https://animalsensepipe.org)
- **Email:** info@ritzylab.com
- **Discussions:** [GitHub Discussions](https://github.com/ritzylab-dev/animalsensepipe/discussions)
- **Built by:** [Ritzy Lab](https://ritzylab.com) · Fremont, CA

---

> *Ritesh Anand · ritzylab.com*
