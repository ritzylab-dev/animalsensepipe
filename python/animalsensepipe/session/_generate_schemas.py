# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Regenerate the .aspipe v0 JSON Schemas from the Pydantic models.

The four schema files in ``schemas/`` are committed to the repo (so a
schema-aware editor can resolve them without running Python), but they
are *derived* artifacts. This script re-emits them. Idempotent: running
twice produces no diff. Wire it into CI to catch model changes that
forget to refresh the schemas.

Usage:
    python -m animalsensepipe.session._generate_schemas
"""

from __future__ import annotations

import json
from pathlib import Path

from .format import AnimalBaseline, Event, Manifest, SiteBaseline


SCHEMAS_DIR = Path(__file__).parent / "schemas"
_DIALECT = "https://json-schema.org/draft/2020-12/schema"

_TARGETS: list[tuple[str, type]] = [
    ("manifest.schema.json", Manifest),
    ("animal_baseline.schema.json", AnimalBaseline),
    ("site_baseline.schema.json", SiteBaseline),
    ("event.schema.json", Event),
]


def _emit_schema(model: type) -> dict:
    schema = model.model_json_schema(mode="validation")
    # Make the dialect explicit so a downstream validator does not have to
    # infer it from Pydantic's defaults.
    schema.setdefault("$schema", _DIALECT)
    schema.setdefault("$id", f"https://animalsensepipe.org/schemas/{model.__name__}.schema.json")
    return schema


def regenerate(out_dir: Path = SCHEMAS_DIR) -> list[Path]:
    """Write all four JSON Schema files to ``out_dir``. Returns the paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for filename, model in _TARGETS:
        schema = _emit_schema(model)
        text = json.dumps(schema, indent=2, sort_keys=True) + "\n"
        target = out_dir / filename
        target.write_text(text)
        written.append(target)
    return written


def main() -> None:
    paths = regenerate()
    for p in paths:
        print(p)


if __name__ == "__main__":
    main()
