<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Python SDK and CLI

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

The `animalsensepipe` Python package is the host-side half of the platform. It covers Layers 2 through 4 of the architecture: ingestion, calibration and fusion, and the ML interface. It also ships the `animalsensepipe` CLI — the entry point referenced in every quickstart.

## Install

From a fresh Python 3.10+ environment, inside this directory:

```bash
pip install -e .          # runtime install (editable)
pip install -e .[dev]     # adds pytest, pytest-cov, ruff
```

You can also install from the repository root with `pip install -e python/` or `pip install -e "python/[dev]"`.

## Package layout

```
animalsensepipe/
├── __init__.py           # version, author, license metadata
├── cli.py                # Typer entry point — `animalsensepipe ...`
├── session/              # .aspipe read/write — see ARCHITECTURE.md §4.3
├── ingest/               # Layer 2 — see ARCHITECTURE.md §4
├── calibration/          # Layer 3 baselines — see ARCHITECTURE.md §5.1–5.2
├── fusion/               # Layer 3 primitives — see ARCHITECTURE.md §5.3–5.5
└── ml/                   # Layer 4 contract — see ARCHITECTURE.md §6
```

Each submodule currently exposes only a placeholder docstring. The substance lands across T004 (`.aspipe` and `session/`), T006 (firmware, which feeds `ingest/`), and T007 (the reference notebook, which exercises `calibration/`, `fusion/`, and `ml/`).

## CLI

The CLI is built on [Typer](https://typer.tiangolo.com/) and registered as the `animalsensepipe` console script. The full command surface is wired in this PR, but most commands are stubs that respond with a `not yet implemented` message that points to [ROADMAP.md](../ROADMAP.md):

```bash
animalsensepipe --version
animalsensepipe --help
animalsensepipe init --kit collar-v0
animalsensepipe deploy --location home --animal max
animalsensepipe run --config session.yaml
animalsensepipe trace verify session.aspipe
animalsensepipe trace report --compliance baseline session.aspipe
```

Every command exits 0 on success. Commands that take a file argument (`run`, `trace verify`, `trace report`) exit 2 with a clear message if the file does not exist.

## Tests

```bash
pytest                          # full suite
pytest --cov=animalsensepipe    # with coverage
ruff check .                    # lint
```

The current suite covers the package version surface and a smoke test for every CLI command. As real behavior replaces the stubs, the suite grows.

## Forward references — coming in future PRs

- Real `.aspipe` read/write (`session/`). Lands in T004.
- Real ingestion service against InfluxDB and TimescaleDB (`ingest/`). Lands after T004.
- Real calibration baselines and fusion primitives. Land in T007 alongside the reference notebook.
- Real reference `ASPModel` (isolation-forest-on-windowed-features). Lands in T007.

For the architectural role of each submodule, see the section references above and [ARCHITECTURE.md](../ARCHITECTURE.md) end-to-end.
