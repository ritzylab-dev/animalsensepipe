# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Pytest fixtures for the .aspipe format test suite.

These fixtures construct valid in-memory `Session` objects (and their
constituent parts) on demand. No binary fixtures are committed to the repo
— archives are built at test time via the `make_session` + `save` round.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable
from uuid import uuid4

import pandas as pd
import pytest

from animalsensepipe.session import (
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


_T0 = datetime(2026, 5, 11, 12, 0, 0, tzinfo=timezone.utc)


def _imu_sensor() -> SensorDescriptor:
    return SensorDescriptor(
        name="imu",
        modality="imu",
        sample_rate_hz=100.0,
        units="m/s^2",
        clock_domain="pack_monotonic",
    )


def _seismic_sensor() -> SensorDescriptor:
    return SensorDescriptor(
        name="seismic",
        modality="seismic",
        sample_rate_hz=500.0,
        units="V",
        clock_domain="site_anchor",
    )


@pytest.fixture
def make_animal_descriptor() -> Callable[..., AnimalDescriptor]:
    def _factory(**overrides: Any) -> AnimalDescriptor:
        defaults: dict[str, Any] = {
            "animal_id": "max",
            "species": "canis_familiaris",
            "age_years": 4.0,
            "weight_kg": 18.5,
            "notes": None,
        }
        defaults.update(overrides)
        return AnimalDescriptor(**defaults)

    return _factory


@pytest.fixture
def make_site_descriptor() -> Callable[..., SiteDescriptor]:
    def _factory(**overrides: Any) -> SiteDescriptor:
        defaults: dict[str, Any] = {
            "site_id": "home_living_room",
            "coordinates": (37.5485, -121.9886),
            "installation_type": "household",
        }
        defaults.update(overrides)
        return SiteDescriptor(**defaults)

    return _factory


@pytest.fixture
def make_pack_descriptor(
    make_animal_descriptor: Callable[..., AnimalDescriptor],
    make_site_descriptor: Callable[..., SiteDescriptor],
) -> Callable[..., PackDescriptor]:
    def _factory(**overrides: Any) -> PackDescriptor:
        role = overrides.pop("role", "animal")
        defaults: dict[str, Any] = {
            "pack_id": "animal_pack_01" if role == "animal" else "site_pack_01",
            "role": role,
            "sensors": [_imu_sensor()] if role == "animal" else [_seismic_sensor()],
        }
        if role == "animal":
            defaults["animal_descriptor"] = make_animal_descriptor()
            defaults["site_descriptor"] = None
        else:
            defaults["animal_descriptor"] = None
            defaults["site_descriptor"] = make_site_descriptor()
        defaults.update(overrides)
        return PackDescriptor(**defaults)

    return _factory


@pytest.fixture
def make_manifest(
    make_pack_descriptor: Callable[..., PackDescriptor],
) -> Callable[..., Manifest]:
    def _factory(**overrides: Any) -> Manifest:
        defaults: dict[str, Any] = {
            "schema_version": "aspipe-v0",
            "session_id": str(uuid4()),
            "session_start": _T0,
            "session_end": _T0 + timedelta(hours=1),
            "created_at": _T0 + timedelta(hours=1, minutes=5),
            "packs": [
                make_pack_descriptor(role="animal"),
                make_pack_descriptor(role="site"),
            ],
        }
        defaults.update(overrides)
        return Manifest(**defaults)

    return _factory


@pytest.fixture
def make_animal_baseline() -> Callable[..., AnimalBaseline]:
    def _factory(**overrides: Any) -> AnimalBaseline:
        defaults: dict[str, Any] = {
            "pack_id": "animal_pack_01",
            "window_start": _T0,
            "window_end": _T0 + timedelta(minutes=30),
            "metrics": {
                "imu.acc_x_mean": 0.013,
                "imu.acc_y_mean": -0.041,
                "imu.acc_z_mean": 9.78,
            },
            "note": None,
        }
        defaults.update(overrides)
        return AnimalBaseline(**defaults)

    return _factory


@pytest.fixture
def make_site_baseline() -> Callable[..., SiteBaseline]:
    def _factory(**overrides: Any) -> SiteBaseline:
        defaults: dict[str, Any] = {
            "pack_id": "site_pack_01",
            "window_start": _T0,
            "window_end": _T0 + timedelta(minutes=30),
            "metrics": {
                "seismic.z_rms": 1.4e-5,
                "env.temperature_c": 21.3,
            },
            "note": None,
        }
        defaults.update(overrides)
        return SiteBaseline(**defaults)

    return _factory


@pytest.fixture
def make_event() -> Callable[..., Event]:
    def _factory(**overrides: Any) -> Event:
        defaults: dict[str, Any] = {
            "timestamp": _T0 + timedelta(minutes=5),
            "type": "deployment_start",
            "source": "sdk",
            "payload": {"version": "0.0.1.dev2"},
        }
        defaults.update(overrides)
        return Event(**defaults)

    return _factory


@pytest.fixture
def make_sample_dataframe() -> Callable[..., pd.DataFrame]:
    def _factory(
        pack_id: str = "animal_pack_01",
        modality: str = "imu",
        n_rows: int = 16,
    ) -> pd.DataFrame:
        ts = pd.date_range(start=_T0, periods=n_rows, freq="10ms", tz="UTC")
        ts = ts.astype("datetime64[ns, UTC]")
        col_x = f"{pack_id}.{modality}.acc_x"
        col_y = f"{pack_id}.{modality}.acc_y"
        col_z = f"{pack_id}.{modality}.acc_z"
        return pd.DataFrame(
            {
                "t": ts,
                col_x: [0.0 + 0.001 * i for i in range(n_rows)],
                col_y: [0.0 - 0.001 * i for i in range(n_rows)],
                col_z: [9.8 + 0.0001 * i for i in range(n_rows)],
            }
        )

    return _factory


@pytest.fixture
def make_session(
    make_manifest: Callable[..., Manifest],
    make_animal_baseline: Callable[..., AnimalBaseline],
    make_site_baseline: Callable[..., SiteBaseline],
    make_event: Callable[..., Event],
    make_sample_dataframe: Callable[..., pd.DataFrame],
) -> Callable[..., Session]:
    def _factory(**overrides: Any) -> Session:
        manifest = overrides.pop("manifest", make_manifest())
        animal_baselines = overrides.pop(
            "animal_baselines", [make_animal_baseline()]
        )
        site_baselines = overrides.pop(
            "site_baselines", [make_site_baseline()]
        )
        events = overrides.pop("events", [make_event()])
        samples = overrides.pop(
            "samples",
            {
                "animal_pack_01": make_sample_dataframe(
                    pack_id="animal_pack_01", modality="imu"
                ),
                "site_pack_01": make_sample_dataframe(
                    pack_id="site_pack_01", modality="seismic"
                ),
            },
        )
        return Session(
            manifest=manifest,
            animal_baselines=animal_baselines,
            site_baselines=site_baselines,
            events=events,
            samples=samples,
        )

    return _factory


@pytest.fixture
def tmp_aspipe_path(tmp_path: Path) -> Path:
    return tmp_path / "session.aspipe"
