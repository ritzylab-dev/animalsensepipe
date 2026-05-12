# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Pydantic v2 models for the .aspipe v0 session-archive format.

The models in this file define the *contract* of a `.aspipe` archive. They
are the single source of truth: the JSON Schemas committed under
`animalsensepipe/session/schemas/` are auto-generated from these classes
(see `_generate_schemas.py`), and the spec at `docs/spec/aspipe-v0.md`
documents the same contract in prose.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Annotated, Literal, Optional
from uuid import UUID

import pandas as pd
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)


SchemaVersion = Literal["aspipe-v0"]
PackRole = Literal["animal", "site"]
SensorModality = Literal[
    "imu", "audio", "gps", "seismic", "env", "magnetic", "video"
]


_SLUG = StringConstraints(pattern=r"^[a-z0-9_]+$", min_length=1, max_length=64)
PackId = Annotated[str, _SLUG]


class _StrictModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_assignment=True,
    )


class AnimalDescriptor(_StrictModel):
    animal_id: str
    species: str
    age_years: Optional[float] = None
    weight_kg: Optional[float] = None
    notes: Optional[str] = None


class SiteDescriptor(_StrictModel):
    site_id: str
    coordinates: Optional[tuple[float, float]] = None
    installation_type: str


class SensorDescriptor(_StrictModel):
    name: str
    modality: SensorModality
    sample_rate_hz: float = Field(gt=0)
    units: str
    clock_domain: str


class PackDescriptor(_StrictModel):
    pack_id: PackId
    role: PackRole
    sensors: list[SensorDescriptor] = Field(default_factory=list)
    animal_descriptor: Optional[AnimalDescriptor] = None
    site_descriptor: Optional[SiteDescriptor] = None

    @model_validator(mode="after")
    def _check_role_descriptor(self) -> "PackDescriptor":
        if self.role == "animal":
            if self.animal_descriptor is None:
                raise ValueError(
                    "animal_descriptor is required when role == 'animal'"
                )
            if self.site_descriptor is not None:
                raise ValueError(
                    "site_descriptor must be unset when role == 'animal'"
                )
        else:  # role == "site"
            if self.site_descriptor is None:
                raise ValueError(
                    "site_descriptor is required when role == 'site'"
                )
            if self.animal_descriptor is not None:
                raise ValueError(
                    "animal_descriptor must be unset when role == 'site'"
                )
        return self


class Manifest(_StrictModel):
    schema_version: SchemaVersion
    session_id: UUID
    session_start: datetime
    session_end: datetime
    created_at: datetime
    packs: list[PackDescriptor] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_window(self) -> "Manifest":
        if self.session_end < self.session_start:
            raise ValueError("session_end must be >= session_start")
        return self


class _BaselineBase(_StrictModel):
    pack_id: PackId
    window_start: datetime
    window_end: datetime
    metrics: dict[str, float] = Field(default_factory=dict)
    note: Optional[str] = None

    @field_validator("metrics", mode="before")
    @classmethod
    def _coerce_metrics(cls, value: object) -> object:
        # Reject string metrics explicitly so ``"not-a-float"`` raises
        # rather than coercing through Python's ``float(str)``.
        if isinstance(value, dict):
            for k, v in value.items():
                if not isinstance(v, (int, float)) or isinstance(v, bool):
                    raise ValueError(
                        f"metric {k!r} must be a number, got {type(v).__name__}"
                    )
        return value

    @model_validator(mode="after")
    def _check_window(self) -> "_BaselineBase":
        if self.window_end < self.window_start:
            raise ValueError("window_end must be >= window_start")
        return self


class AnimalBaseline(_BaselineBase):
    pass


class SiteBaseline(_BaselineBase):
    pass


class Event(_StrictModel):
    timestamp: datetime
    type: str
    source: str = "sdk"
    payload: dict[str, object] = Field(default_factory=dict)


@dataclass
class Session:
    """In-memory representation of one .aspipe session.

    A `Session` is a thin container; the validated parts live in `manifest`,
    `animal_baselines`, `site_baselines`, and `events` (all Pydantic models),
    plus a per-pack mapping of sample DataFrames keyed by `pack_id`.
    """

    manifest: Manifest
    animal_baselines: list[AnimalBaseline] = field(default_factory=list)
    site_baselines: list[SiteBaseline] = field(default_factory=list)
    events: list[Event] = field(default_factory=list)
    samples: dict[str, pd.DataFrame] = field(default_factory=dict)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Session):
            return NotImplemented
        if self.manifest != other.manifest:
            return False
        if self.animal_baselines != other.animal_baselines:
            return False
        if self.site_baselines != other.site_baselines:
            return False
        if self.events != other.events:
            return False
        if set(self.samples.keys()) != set(other.samples.keys()):
            return False
        for k in self.samples:
            if not self.samples[k].equals(other.samples[k]):
                return False
        return True
