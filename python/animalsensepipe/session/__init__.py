# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Session loading, .aspipe format I/O, and integrity verification.

Public surface (re-exported here for convenience):

- Pydantic format models — `Manifest`, `PackDescriptor`, `AnimalDescriptor`,
  `SiteDescriptor`, `SensorDescriptor`, `AnimalBaseline`, `SiteBaseline`,
  `Event`, and the `Session` container.
- I/O — `load`, `save`.
- Integrity — `IntegrityChain`, `verify_integrity` (alias of
  `IntegrityChain.verify`).

See `docs/spec/aspipe-v0.md` for the format specification.
"""

from .format import (
    AnimalBaseline,
    AnimalDescriptor,
    Event,
    Manifest,
    PackDescriptor,
    SensorDescriptor,
    Session,
    SiteBaseline,
    SiteDescriptor,
)
from .integrity import IntegrityChain
from .integrity import verify as verify_integrity
from .io import load, save

__all__ = [
    "AnimalBaseline",
    "AnimalDescriptor",
    "Event",
    "IntegrityChain",
    "Manifest",
    "PackDescriptor",
    "SensorDescriptor",
    "Session",
    "SiteBaseline",
    "SiteDescriptor",
    "load",
    "save",
    "verify_integrity",
]
