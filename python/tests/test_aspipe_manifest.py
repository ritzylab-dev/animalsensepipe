# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Manifest schema tests for the .aspipe v0 format."""

from __future__ import annotations

from datetime import timedelta

import pytest
from pydantic import ValidationError

from animalsensepipe.session.format import (
    AnimalDescriptor,
    Manifest,
    PackDescriptor,
    SensorDescriptor,
    SiteDescriptor,
)


def test_manifest_accepts_minimal_valid_input(make_manifest) -> None:
    manifest = make_manifest()
    assert manifest.schema_version == "aspipe-v0"
    assert manifest.session_start < manifest.session_end


def test_manifest_requires_schema_version(make_manifest) -> None:
    base = make_manifest().model_dump()
    base.pop("schema_version")
    with pytest.raises(ValidationError):
        Manifest(**base)


def test_manifest_requires_session_id(make_manifest) -> None:
    base = make_manifest().model_dump()
    base.pop("session_id")
    with pytest.raises(ValidationError):
        Manifest(**base)


def test_manifest_rejects_invalid_uuid(make_manifest) -> None:
    base = make_manifest().model_dump()
    base["session_id"] = "not-a-uuid"
    with pytest.raises(ValidationError):
        Manifest(**base)


def test_manifest_requires_session_start_and_end(make_manifest) -> None:
    base = make_manifest().model_dump()
    base.pop("session_start")
    with pytest.raises(ValidationError):
        Manifest(**base)
    base = make_manifest().model_dump()
    base.pop("session_end")
    with pytest.raises(ValidationError):
        Manifest(**base)


def test_manifest_rejects_end_before_start(make_manifest) -> None:
    m = make_manifest()
    bad_end = m.session_start - timedelta(seconds=1)
    with pytest.raises(ValidationError):
        make_manifest(session_end=bad_end)


def test_manifest_accepts_multiple_packs(
    make_manifest, make_pack_descriptor
) -> None:
    manifest = make_manifest(
        packs=[
            make_pack_descriptor(role="animal", pack_id="animal_pack_01"),
            make_pack_descriptor(role="animal", pack_id="animal_pack_02"),
            make_pack_descriptor(role="site", pack_id="site_pack_01"),
        ]
    )
    assert len(manifest.packs) == 3
    assert sum(p.role == "animal" for p in manifest.packs) == 2
    assert sum(p.role == "site" for p in manifest.packs) == 1


def test_manifest_pack_descriptor_requires_role() -> None:
    with pytest.raises(ValidationError):
        PackDescriptor(
            pack_id="x",
            sensors=[],
            animal_descriptor=AnimalDescriptor(animal_id="a", species="dog"),
        )


def test_manifest_pack_animal_requires_descriptor() -> None:
    with pytest.raises(ValidationError):
        PackDescriptor(
            pack_id="animal_pack_01",
            role="animal",
            sensors=[
                SensorDescriptor(
                    name="imu",
                    modality="imu",
                    sample_rate_hz=100.0,
                    units="m/s^2",
                    clock_domain="pack_monotonic",
                )
            ],
        )


def test_manifest_pack_site_requires_descriptor() -> None:
    with pytest.raises(ValidationError):
        PackDescriptor(
            pack_id="site_pack_01",
            role="site",
            sensors=[
                SensorDescriptor(
                    name="seismic",
                    modality="seismic",
                    sample_rate_hz=500.0,
                    units="V",
                    clock_domain="site_anchor",
                )
            ],
        )


def test_manifest_pack_role_descriptor_mismatch_raises(
    make_animal_descriptor, make_site_descriptor
) -> None:
    # Animal role with site_descriptor only is invalid.
    with pytest.raises(ValidationError):
        PackDescriptor(
            pack_id="x",
            role="animal",
            sensors=[],
            site_descriptor=make_site_descriptor(),
        )
    # Site role with animal_descriptor only is invalid.
    with pytest.raises(ValidationError):
        PackDescriptor(
            pack_id="x",
            role="site",
            sensors=[],
            animal_descriptor=make_animal_descriptor(),
        )


def test_manifest_pack_animal_with_extra_site_descriptor_raises(
    make_animal_descriptor, make_site_descriptor
) -> None:
    """Animal-role pack must NOT carry a site_descriptor too."""
    with pytest.raises(ValidationError):
        PackDescriptor(
            pack_id="animal_pack_01",
            role="animal",
            sensors=[],
            animal_descriptor=make_animal_descriptor(),
            site_descriptor=make_site_descriptor(),
        )


def test_manifest_pack_site_with_extra_animal_descriptor_raises(
    make_animal_descriptor, make_site_descriptor
) -> None:
    """Site-role pack must NOT carry an animal_descriptor too."""
    with pytest.raises(ValidationError):
        PackDescriptor(
            pack_id="site_pack_01",
            role="site",
            sensors=[],
            site_descriptor=make_site_descriptor(),
            animal_descriptor=make_animal_descriptor(),
        )


def test_manifest_emits_json_schema() -> None:
    schema = Manifest.model_json_schema()
    assert isinstance(schema, dict)
    assert "$defs" in schema or "properties" in schema
    # Pydantic v2 emits Draft 2020-12 by default.
    assert schema.get("$schema", "").endswith("/2020-12/schema") or (
        "properties" in schema
    )
