<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Contributing to AnimalSensePipe

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

---

## Welcome

Thanks for considering a contribution to AnimalSensePipe. This is an Apache 2.0, Ritzy Lab open-source project authored and maintained by Ritesh Anand. It is the open infrastructure layer between a biological sensor — an animal — and the digital models that read what the animal is already telling us. The most valuable contribution at this stage is a real-world deployment; the second most valuable is the boring scaffolding (drivers, tests, docs) that makes the next deployment easier than the last. Both are welcome on equal terms.

---

## Code of conduct

This project follows the Contributor Covenant v2.1. Read it in [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before you open an issue, comment on a PR, or post in Discussions.

---

## Ways to contribute

Five paths, mirroring the contributor table in [README.md](README.md). Each path has a `good-first-issue` tag — filter the issue tracker by label to find an entry point sized for a first PR.

### Build hardware

PCB layout, 3D-printed enclosures, sensor selection, RF performance, antenna placement, environmental sealing — the physical half of the platform. The reference packs are deliberately built from commodity parts so that the supply chain stays open and the boards stay forkable. Look for `good-first-issue · hardware`.

### Write firmware

Embedded C (and increasingly Rust) on ESP32-S3 and Linux-based packs, on top of [EmbedIQ](https://embediq.com). Driver implementations behind the `asp_sensor_driver_t` interface (see ARCHITECTURE.md §3.1), time-sync, on-device calibration, ring-buffer + egress. Look for `good-first-issue · firmware`.

### Train models

The MVP-1 reference model is an isolation-forest-on-windowed-features anomaly detector — deliberately a baseline, not a research result. Stronger models, better feature engineering, and per-species priors are all open territory. The plug-in contract is `ASPModel` in ARCHITECTURE.md §6.1 — anything that satisfies it works. Look for `good-first-issue · ml`.

### Run a deployment

If you have a pet, a farm, a field site, or a partner institution, a real-world deployment is the single most valuable contribution at this stage. Reference deployments are non-invasive, follow established field-research protocols, and publish a `.aspipe` session file back to the community. Look for `good-first-issue · field`.

### Document and translate

Writers, designers, and community-builders keep the project legible to the people we want to reach. Quickstart polish, build-photo walkthroughs, translations of the reference docs, and accessibility improvements all count. Look for `good-first-issue · docs`.

---

## Development setup

```bash
git clone https://github.com/ritzylab-dev/animalsensepipe.git
cd animalsensepipe
pip install -e "python/[dev]"
animalsensepipe --help
```

This installs the package in editable mode with the development extras (`pytest`, `pytest-cov`, `ruff`). The CLI is registered as `animalsensepipe` and exposes the command surface documented in [README.md](README.md) and [ARCHITECTURE.md](ARCHITECTURE.md). Most subcommands are still stubs at this stage and respond with a `not yet implemented` message that points to [ROADMAP.md](ROADMAP.md); the surface exists so future PRs can fill it in without churning the CLI shape.

More detail — including troubleshooting and per-platform notes — lives in [python/README.md](python/README.md).

---

## Branching and pull requests

The git strategy is locked. Do not improvise.

- **`main`** is the stable branch. Releases are cut from here. Contributors do not push to it directly.
- **`dev`** is the active development branch. All work lands here first.
- **Contributors branch from `dev`** using one of these prefix conventions: `feature/<short-name>`, `fix/<short-name>`, `docs/<short-name>`. Open the PR back to `dev`.
- **PRs targeting `main` will be closed** unless they are release PRs opened by the maintainer (Ritesh) merging `dev → main`.
- **SemVer tags** are cut from `dev → main` merges. Pre-1.0 releases make no compatibility promises across minor versions, but every breaking change is documented in [CHANGELOG.md](CHANGELOG.md) with a one-version deprecation path where practical.

Keep PRs small enough to review in one sitting. If a change crosses architectural layers (firmware ↔ ingestion, ingestion ↔ Python SDK), split it. Reviewers will ask you to split it anyway.

---

## Commit messages

Imperative present tense, scope-prefixed. Examples that read well in `git log --oneline`:

```
docs: add CONTRIBUTING.md
firmware(drivers): add LSM6DSV scaffold
python(cli): wire trace verify stub
python(fusion): add windowed primitive
hardware(animal_pack): bump LDO to AP2112K
```

The scope in parentheses is optional but encouraged when the area is obvious. One logical change per commit. Multi-commit PRs are welcome; one giant squash-commit is not.

---

## Attribution requirement

Every new source file in this repository must include the canonical 3-line header, in the appropriate comment syntax for the language:

```
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
```

Comment syntax per language:

- Python, shell, YAML, TOML, Makefile: `#`
- C, C++, Rust, JavaScript, TypeScript: `//`
- HTML, Markdown: `<!-- ... -->`

Every new Markdown file additionally carries the author front-matter line near the top:

```
> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0
```

Ritesh Anand is the copyright holder. Ritzy Lab is the parent project and brand. The two are not interchangeable — keep them in the right slots.

---

## Adding yourself to AUTHORS

Contributors are listed in [AUTHORS](AUTHORS) in alphabetical order by surname. Add yourself in the same PR as your first accepted contribution. Format:

```
Firstname Lastname <email@example.com>
  Short description of your contribution area (optional)
  Affiliation (optional)
```

Pick whichever email you are comfortable having in a public file.

---

## Running tests

The Python test suite uses `pytest`:

```bash
cd python
pytest
```

Coverage and linting:

```bash
pytest --cov=animalsensepipe
ruff check .
```

The test suite is intentionally small at this stage — it covers the package version surface and the CLI smoke surface. As real behavior replaces the stubs, the suite grows. Every behavioral PR should include tests for the behavior it adds; pure-scaffold PRs (folder skeleton, doc-only changes) do not need new tests.

Firmware tests live alongside the EmbedIQ build and are documented in [firmware/README.md](firmware/) once that material lands.

---

## Asking questions

- **GitHub Discussions:** [https://github.com/ritzylab-dev/animalsensepipe/discussions](https://github.com/ritzylab-dev/animalsensepipe/discussions) — design questions, deployment war-stories, "is this a good fit for my project?" threads.
- **Email:** `info@ritzylab.com` — for anything that does not belong in public, including partner inquiries, ethics-board questions, and security reports.

Issue trackers are for issues — defects, feature requests with a clear acceptance criterion, and tracked tasks. Use Discussions for open-ended conversation.

---

## License agreement

By submitting a pull request to this repository, you agree that your contribution is licensed under the Apache License 2.0 (see [LICENSE](LICENSE) and [NOTICE](NOTICE)). The Apache 2.0 license is permissive — you keep your copyright on your contribution, and you grant the project (and everyone downstream) the right to use, modify, and redistribute it.

No CLA, no copyright assignment, no patent surprises. The license is the agreement.

---

> *Ritesh Anand · ritzylab.com*
