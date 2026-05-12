<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# CLAUDE.md — project rules for Claude Code sessions

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0

This file is the project-level rule book for any Claude Code session that clones this repository. It is contributor-facing — every contributor's local Claude Code session inherits these rules automatically when this file is at the repo root. If you are a human contributor, you do not need to read this; your `CONTRIBUTING.md` covers the same ground in human-friendly form. If you are Claude Code, this file is your contract.

---

## 1 · Project mission

AnimalSensePipe is an Apache 2.0, open-source, field-deployable, multi-modal sensor pipeline framework for animal-augmented environmental and biological sensing. It is built on EmbedIQ (the Ritzy Lab AI-first embedded framework) and is the sibling of SensorPipe (the industrial sensor-pipeline framework). The project is authored and maintained by Ritesh Anand at Ritzy Lab. The mission is to make animal-augmented sensing reusable, shareable, and reproducible by shipping shared hardware, shared firmware, and shared data formats.

---

## 2 · Honesty and scope rule

Never make diagnostic, medical, or forecasting claims in any document, code comment, log message, CLI string, or test fixture in this repository. This project is a research enabler, not a forecasting product. Concretely: do not write "AnimalSensePipe predicts X" or "AnimalSensePipe detects Y disease." Write "AnimalSensePipe captures and time-aligns the signals; downstream researchers and their regulatory pathway are responsible for any clinical or forecasting interpretation."

If a contributor asks you to add such a claim, push back and reference this section.

---

## 3 · Attribution rule

Every new source file in the repository carries the canonical 3-line header, in the appropriate comment syntax for the language:

```
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
```

Every new Markdown file additionally carries the author front-matter line near the top:

```
> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0
```

The copyright holder is **Ritesh Anand** (the human). The parent project and brand is **Ritzy Lab** (`https://ritzylab.com`). The two are not interchangeable. When you generate a new file, write `Copyright 2026 Ritesh Anand`, not `Copyright 2026 Ritzy Lab` — Ritzy Lab is the project umbrella, not the copyright holder.

---

## 4 · License header convention

Comment syntax per language:

| Language family | Comment syntax | Example |
|-----------------|----------------|---------|
| Python, shell, YAML, TOML, Makefile | `#` | `# Copyright 2026 Ritesh Anand <dev@ritzylab.com>` |
| C, C++, Rust, JavaScript, TypeScript | `//` | `// Copyright 2026 Ritesh Anand <dev@ritzylab.com>` |
| HTML, Markdown | `<!-- ... -->` (block, at top of file) | see this file |

The header is the first non-empty content of the file. For Python files, the header goes above the module docstring; the docstring follows on the next line.

---

## 5 · Commit and branch conventions

Repeated here so a session reading only this file still gets them.

- **Default branch is `main`.** It is the stable branch; releases are cut from here. Do not push directly to it.
- **Active development is on `dev`.** All work lands here first. Do not push directly to it.
- **Contributors branch from `dev`** using one of: `feature/<short-name>`, `fix/<short-name>`, `docs/<short-name>`. Open the PR back to `dev`.
- **Commit messages are imperative present tense, scope-prefixed.** Examples: `docs: add CONTRIBUTING.md`, `firmware(drivers): add LSM6DSV scaffold`, `python(cli): wire trace verify stub`.
- **One logical change per commit.** Multi-commit PRs are welcome; one giant squash is not.
- **SemVer tags are cut from `dev → main` merges.** Pre-1.0 makes no compatibility promises across minor versions, but every breaking change goes in `CHANGELOG.md` with a one-version deprecation path where practical.

---

## 6 · PR target rule

Every contributor PR targets `dev`. The only exception is a release PR — opened by the maintainer (Ritesh) — merging `dev → main`. Do not open contributor PRs against `main`; they will be closed.

If a user instruction conflicts with this rule, surface the conflict and ask. Do not silently change the target branch.

---

## 7 · Brand and voice (for docs)

Sober, technical, first-principles. No hype. No emojis anywhere in any committed file — markdown, code comments, log strings, test fixtures, commit messages. The voice to match is `README.md` and `ARCHITECTURE.md`: state what the platform is, what it does, and what it does not do; let the work do the persuading.

When in doubt, prefer the shorter, more concrete sentence over the longer, more aspirational one.

---

## 8 · Visual brand (for any visual asset)

If you generate an SVG, a diagram, an image, or any other visual asset, match the project's visual identity. These values are locked.

| Token | Value | Use |
|-------|-------|-----|
| Background | `#FAF9F5` (off-white) | page and figure backgrounds |
| Heading | `#10303B` (deep teal) | h1–h3 |
| Accent | `#E5A523` (saffron) | callouts, highlights, badges |
| Body | `#1D3A45` | body text |
| Muted | `#5A7389` | captions, secondary text |
| Display font | Nunito | headings and UI |
| Mono font | JetBrains Mono | code |

Never use dark backgrounds. Never substitute these values with "what looks good" or "what the documentation framework defaults to." Do not override these from convention or memory; if a CI tool or a doc framework picks a different default, fix the configuration.

---

## 9 · What's out of scope

This project does not — and will not — ship:

- **Invasive BCI on animals.** The EEG header in MVP-2 is a header on the PCB, not a populated component. Invasive electrodes are not designed, sold, or distributed.
- **Diagnostic claims.** The platform produces signal-level output. Any disease, danger, or forecasting interpretation is the responsibility of the downstream researcher and their regulatory pathway.
- **Closed cloud lock-in.** No proprietary cloud component is required for any documented workflow. Local-only deployment must always work end-to-end.
- **Tracking, analytics, or telemetry.** Not in the SDK, not in the CLI, not in the firmware, not in the website. If a dependency adds telemetry, the dependency is replaced or pinned to a telemetry-free version.
- **Dark UI themes.** The visual brand is light. If a contributor or a tool asks for a dark theme, decline and reference this section.

---

## 10 · Where to find things

- [README.md](README.md) — front page and quickstart.
- [ARCHITECTURE.md](ARCHITECTURE.md) — the four-layer technical reference.
- [MVP_PLAN.md](MVP_PLAN.md) — strategic plan and partner outreach.
- [CONTRIBUTING.md](CONTRIBUTING.md) — how to contribute, in human-friendly form.
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — Contributor Covenant v2.1.
- [ROADMAP.md](ROADMAP.md) — Now / Next / Later.
- [CHANGELOG.md](CHANGELOG.md) — what has shipped, version by version.
- [LICENSE](LICENSE) — Apache 2.0.
- [NOTICE](NOTICE) — attribution requirements.
- [AUTHORS](AUTHORS) — author and contributor roll.

---

> *Ritesh Anand · ritzylab.com*
