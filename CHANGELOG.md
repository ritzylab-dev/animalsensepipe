# Changelog

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0
> Copyright © 2026 Ritesh Anand.

All notable changes to AnimalSensePipe will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Pre-1.0 releases (the MVP-1 and MVP-2 timeframes) make no compatibility promises across minor versions, but every breaking change is documented here and accompanied by a one-version deprecation path where practical. The stable surfaces — the Layer 1 driver interface, the `.aspipe` schema, and the `ASPModel` Protocol — will be versioned conservatively. See [ARCHITECTURE.md §8](ARCHITECTURE.md) for details.

---

## [Unreleased]

### Added

- Initial repository scaffolding: `README.md`, `LICENSE`, `NOTICE`, `ARCHITECTURE.md`, `MVP_PLAN.md`, `.gitignore`, `.editorconfig`, `AUTHORS`, `CHANGELOG.md`.
- Apache 2.0 license throughout with copyright held by Ritesh Anand.
- Attribution standard: every file in the repo carries `Author: Ritesh Anand` and identifies AnimalSensePipe as a Ritzy Lab open-source project.
- T002: Foundation docs (`CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `ROADMAP.md`, project-level `CLAUDE.md`), repository folder skeleton (`hardware/`, `firmware/`, `python/`, `notebooks/`, `docs/`), and the Python package scaffold (`pyproject.toml`, `animalsensepipe` Typer CLI with stubs for every command claimed by `README.md` and `ARCHITECTURE.md`).
- T003: `.aspipe` v0 session-archive format end-to-end. Pydantic v2 models for `Manifest`, `PackDescriptor`, `AnimalDescriptor`, `SiteDescriptor`, `SensorDescriptor`, `AnimalBaseline`, `SiteBaseline`, `Event`, and the `Session` container in `animalsensepipe.session`; per-pack samples Parquet read/write; SHA-256 chained `INTEGRITY` algorithm with verification result types; tar+zstd `save`/`load` round-trip; auto-emitted JSON Schemas (Draft 2020-12) under `animalsensepipe/session/schemas/` plus an idempotent `_generate_schemas.py`; formal spec at `docs/spec/aspipe-v0.md` and a spec directory README. New runtime dependencies: `pydantic`, `pyyaml`, `pyarrow`, `zstandard`, `pandas`. Test suite expanded from 11 to 74 tests under strict TDD discipline (red-phase commits precede implementation in the `task/T003-*` branch history).

### Changed

- `animalsensepipe trace verify <file>` is now a real verification tool against `.aspipe` archives, not a stub. Exit codes: 0 on PASS, 1 on FAIL (tamper, corrupt archive, manifest validation error, or any I/O error inside the archive), 2 if `<file>` does not exist. Output uses a `rich.Table` of per-file SHA-256 hashes plus the chain hash.
- Package `__version__` bumped from `0.0.1.dev1` to `0.0.1.dev2`.
- T004: README site-pack cost envelope corrected from `$80 – $150` to `$180 – $250` based on first end-to-end vendor verification at major US distributors. Original envelope predated the lookup; verified floor is driven by the SM-24 geophone (~$70), an IP66/IP68 enclosure (~$42), and the wall-power-plus-battery-backup pair (~$48). Animal-pack envelope unchanged.

### Added

- T004: Hardware Bill of Materials. `hardware/BOM.md` (human-readable per-pack tables with subtotals) and `hardware/BOM.csv` (RFC 4180, 20 line items, parseable by `csv.DictReader`). Every part carries a verified vendor SKU, current US-distributor price (verified 2026-05-12), and a datasheet URL. Two documented substitutions: LSM6DSV → LSM6DSV16X (animal-pack IMU) and ICS-40730 → ICS-43434 (site-pack measurement mic) — both because no first-tier distributor stocks the original part. Hardware READMEs (`hardware/README.md`, `hardware/animal_pack/README.md`, `hardware/site_pack/README.md`) expanded from T002 stubs with pack envelopes, per-sensor justifications, and explicit Forward references sections.

---

> © 2026 Ritesh Anand · Ritzy Lab open-source · Apache 2.0
