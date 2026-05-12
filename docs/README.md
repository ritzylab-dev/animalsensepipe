<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# Documentation

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

This directory holds the long-form documentation for AnimalSensePipe. The top-level documents — [README.md](../README.md), [ARCHITECTURE.md](../ARCHITECTURE.md), [MVP_PLAN.md](../MVP_PLAN.md), [ROADMAP.md](../ROADMAP.md), [CONTRIBUTING.md](../CONTRIBUTING.md), [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md), [CHANGELOG.md](../CHANGELOG.md) — remain at the repository root. The Markdown files in this directory go deeper: build steps, deployment walkthroughs, and per-layer extension guides.

## Planned documents

- `quickstart.md` — annotated version of the README quickstart with troubleshooting and per-platform notes.
- `building_the_animal_pack.md` — assembly walkthrough with photos for the v0 animal pack.
- `building_the_site_pack.md` — same, for the site pack, including outdoor-deployment notes.
- `deploying.md` — end-to-end deployment guide: from "I have the parts" to "I have a `.aspipe` file the model can consume."
- `extending.md` — how to add a new sensor driver, a new storage backend, or a new `ASPModel` implementation.

## Forward references — coming in future PRs

- The build-and-deploy guides. Land with the first reference deployment.
- The extension guide. Lands once the driver, backend, and ML plug-in contracts have been exercised by real implementations.
- An architecture diagram in SVG / Mermaid form. Lands in T009.

For the four-layer technical structure these documents will expand on, see [ARCHITECTURE.md](../ARCHITECTURE.md).
