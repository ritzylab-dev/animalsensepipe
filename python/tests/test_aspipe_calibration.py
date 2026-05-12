# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Calibration baseline tests for the .aspipe v0 format."""

from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from animalsensepipe.session.format import AnimalBaseline, SiteBaseline


def test_animal_baseline_minimal_valid(make_animal_baseline) -> None:
    baseline = make_animal_baseline()
    assert baseline.pack_id == "animal_pack_01"
    assert baseline.window_start < baseline.window_end
    assert all(isinstance(v, float) for v in baseline.metrics.values())


def test_animal_baseline_window_required(make_animal_baseline) -> None:
    base = make_animal_baseline().model_dump()
    base.pop("window_start")
    with pytest.raises(ValidationError):
        AnimalBaseline(**base)
    base = make_animal_baseline().model_dump()
    base.pop("window_end")
    with pytest.raises(ValidationError):
        AnimalBaseline(**base)


def test_animal_baseline_metrics_typed(make_animal_baseline) -> None:
    base = make_animal_baseline().model_dump()
    base["metrics"] = {"imu.x": "not-a-float"}
    with pytest.raises(ValidationError):
        AnimalBaseline(**base)


def test_site_baseline_minimal_valid(make_site_baseline) -> None:
    baseline = make_site_baseline()
    assert baseline.pack_id == "site_pack_01"
    assert "seismic.z_rms" in baseline.metrics


def test_animal_baseline_rejects_window_end_before_start(
    make_animal_baseline,
) -> None:
    base = make_animal_baseline()
    with pytest.raises(ValidationError):
        make_animal_baseline(window_end=base.window_start.replace(
            year=base.window_start.year - 1
        ))


def test_baselines_serialize_to_json(
    make_animal_baseline, make_site_baseline
) -> None:
    a = make_animal_baseline()
    s = make_site_baseline()
    a_json = a.model_dump_json()
    s_json = s.model_dump_json()
    a_back = json.loads(a_json)
    s_back = json.loads(s_json)
    assert a_back["pack_id"] == "animal_pack_01"
    assert s_back["pack_id"] == "site_pack_01"
    # Determinism: serialising twice yields identical bytes.
    assert a.model_dump_json() == a_json
    assert s.model_dump_json() == s_json
