# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Event log tests for the .aspipe v0 format."""

from __future__ import annotations

import io
import json

import pytest
from pydantic import ValidationError

from animalsensepipe.session.format import Event


def test_event_minimal_valid(make_event) -> None:
    e = make_event()
    assert e.type == "deployment_start"
    assert e.source == "sdk"
    assert isinstance(e.payload, dict)


def test_event_requires_timestamp_and_type(make_event) -> None:
    base = make_event().model_dump()
    base.pop("timestamp")
    with pytest.raises(ValidationError):
        Event(**base)
    base = make_event().model_dump()
    base.pop("type")
    with pytest.raises(ValidationError):
        Event(**base)


def test_event_serializes_to_jsonl(make_event) -> None:
    e1 = make_event()
    e2 = make_event(type="anomaly_detected", payload={"score": 0.92})
    line1 = e1.model_dump_json()
    line2 = e2.model_dump_json()
    # No newline embedded in a single event's JSON.
    assert "\n" not in line1
    assert "\n" not in line2
    # Each line is independently parseable.
    assert json.loads(line1)["type"] == "deployment_start"
    assert json.loads(line2)["type"] == "anomaly_detected"


def test_eventlog_parses_jsonl_stream(make_event) -> None:
    events = [
        make_event(type="deployment_start"),
        make_event(type="calibration"),
        make_event(type="anomaly_detected", payload={"score": 0.7}),
    ]
    stream = io.StringIO()
    for e in events:
        stream.write(e.model_dump_json() + "\n")
    stream.seek(0)
    parsed = [Event.model_validate_json(line) for line in stream if line.strip()]
    assert len(parsed) == 3
    assert [e.type for e in parsed] == [
        "deployment_start",
        "calibration",
        "anomaly_detected",
    ]
