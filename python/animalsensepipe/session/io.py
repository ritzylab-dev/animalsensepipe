# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Read and write `.aspipe` v0 session archives.

A `.aspipe` file is a Zstandard-compressed tar (POSIX ustar) containing:

```
session-<uuid>.aspipe/
├── manifest.yaml
├── samples/<pack_id>.parquet
├── calibration/animal_baseline.json
├── calibration/site_baseline.json
├── events/eventlog.jsonl
└── INTEGRITY
```

`save(session, path)` writes one. `load(path)` reads one back into a
`Session`. The on-disk INTEGRITY file is computed from the *extracted*
archive contents and lets `verify(archive_dir)` detect tampering.
"""

from __future__ import annotations

import io
import json
import tarfile
import tempfile
from pathlib import Path
from typing import Iterable

import pandas as pd
import yaml
import zstandard

from .format import (
    AnimalBaseline,
    Event,
    Manifest,
    Session,
    SiteBaseline,
)
from .integrity import INTEGRITY_FILENAME, IntegrityChain
from .samples import read_samples_parquet, write_samples_parquet


_MANIFEST_NAME = "manifest.yaml"
_ANIMAL_BASELINE_NAME = "calibration/animal_baseline.json"
_SITE_BASELINE_NAME = "calibration/site_baseline.json"
_EVENTLOG_NAME = "events/eventlog.jsonl"


def _resolve_save_path(session: Session, path: Path) -> Path:
    path = Path(path)
    if path.is_dir():
        return path / f"session-{session.manifest.session_id}.aspipe"
    if path.suffix == "":
        return path.with_suffix(".aspipe")
    return path


def _write_session_to_dir(session: Session, work: Path) -> None:
    work.mkdir(parents=True, exist_ok=True)
    (work / "samples").mkdir(exist_ok=True)
    (work / "calibration").mkdir(exist_ok=True)
    (work / "events").mkdir(exist_ok=True)

    manifest_dict = json.loads(session.manifest.model_dump_json())
    (work / _MANIFEST_NAME).write_text(
        yaml.safe_dump(manifest_dict, sort_keys=True, default_flow_style=False)
    )

    for pack_id, df in sorted(session.samples.items()):
        write_samples_parquet(df, work / "samples" / f"{pack_id}.parquet")

    animal_baselines_payload = [
        json.loads(b.model_dump_json())
        for b in sorted(session.animal_baselines, key=lambda b: b.pack_id)
    ]
    (work / _ANIMAL_BASELINE_NAME).write_text(
        json.dumps(animal_baselines_payload, sort_keys=True, indent=2)
    )

    site_baselines_payload = [
        json.loads(b.model_dump_json())
        for b in sorted(session.site_baselines, key=lambda b: b.pack_id)
    ]
    (work / _SITE_BASELINE_NAME).write_text(
        json.dumps(site_baselines_payload, sort_keys=True, indent=2)
    )

    eventlog_lines = [e.model_dump_json() for e in session.events]
    (work / _EVENTLOG_NAME).write_text(
        "\n".join(eventlog_lines) + ("\n" if eventlog_lines else "")
    )

    chain = IntegrityChain.compute(work)
    (work / INTEGRITY_FILENAME).write_text(
        IntegrityChain.format_integrity_file(chain)
    )


def _tar_dir(work: Path) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:") as tar:
        # Deterministic order: lexicographic over relative paths.
        for p in sorted(work.rglob("*")):
            if not p.is_file():
                continue
            tar.add(p, arcname=p.relative_to(work).as_posix())
    return buf.getvalue()


def save(session: Session, path: Path, level: int = 10) -> Path:
    """Write ``session`` to ``path`` as a v0 `.aspipe` archive.

    If ``path`` is an existing directory, the filename
    ``session-<uuid>.aspipe`` is used inside it. Returns the path written.
    """
    out_path = _resolve_save_path(session, path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="aspipe-save-") as td:
        work = Path(td) / "archive"
        _write_session_to_dir(session, work)
        tar_bytes = _tar_dir(work)

    compressed = zstandard.ZstdCompressor(level=level).compress(tar_bytes)
    out_path.write_bytes(compressed)
    return out_path


def _extract_archive(path: Path, dest: Path) -> None:
    raw = path.read_bytes()
    try:
        decompressed = zstandard.ZstdDecompressor().decompress(raw)
    except zstandard.ZstdError as e:
        raise ValueError(f"not a valid zstd archive: {e}") from e
    try:
        with tarfile.open(fileobj=io.BytesIO(decompressed), mode="r:") as tar:
            for member in tar.getmembers():
                if not member.isfile():
                    continue
                target = dest / member.name
                target.parent.mkdir(parents=True, exist_ok=True)
                f = tar.extractfile(member)
                if f is None:
                    continue
                target.write_bytes(f.read())
    except tarfile.TarError as e:
        raise ValueError(f"not a valid tar archive: {e}") from e


def _read_baselines_json(text: str, model: type) -> list:
    payload = json.loads(text) if text.strip() else []
    if not isinstance(payload, list):
        raise ValueError("baseline file must contain a JSON array")
    return [model.model_validate(item) for item in payload]


def _read_eventlog_jsonl(text: str) -> list[Event]:
    events: list[Event] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        events.append(Event.model_validate_json(line))
    return events


def _list_pack_ids(samples_dir: Path) -> Iterable[str]:
    if not samples_dir.exists():
        return []
    for p in sorted(samples_dir.glob("*.parquet")):
        yield p.stem


def load(path: Path) -> Session:
    """Load a `.aspipe` archive at ``path`` into a :class:`Session`."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Session file not found: {path}")

    with tempfile.TemporaryDirectory(prefix="aspipe-load-") as td:
        work = Path(td)
        _extract_archive(path, work)

        manifest_path = work / _MANIFEST_NAME
        if not manifest_path.exists():
            raise ValueError(
                f"archive is missing required {_MANIFEST_NAME!r}"
            )
        manifest_dict = yaml.safe_load(manifest_path.read_text()) or {}
        manifest = Manifest.model_validate(manifest_dict)

        animal_path = work / _ANIMAL_BASELINE_NAME
        animal_baselines = (
            _read_baselines_json(animal_path.read_text(), AnimalBaseline)
            if animal_path.exists()
            else []
        )
        site_path = work / _SITE_BASELINE_NAME
        site_baselines = (
            _read_baselines_json(site_path.read_text(), SiteBaseline)
            if site_path.exists()
            else []
        )

        eventlog_path = work / _EVENTLOG_NAME
        events = (
            _read_eventlog_jsonl(eventlog_path.read_text())
            if eventlog_path.exists()
            else []
        )

        samples: dict[str, pd.DataFrame] = {}
        for pack_id in _list_pack_ids(work / "samples"):
            samples[pack_id] = read_samples_parquet(
                work / "samples" / f"{pack_id}.parquet"
            )

        return Session(
            manifest=manifest,
            animal_baselines=animal_baselines,
            site_baselines=site_baselines,
            events=events,
            samples=samples,
        )


def verify_integrity_from_archive(path: Path) -> tuple[Session, "VerifyOutcome"]:
    """Extract ``path`` and run integrity verification on it.

    Returns the loaded :class:`Session` plus the verification outcome
    (which carries the per-file hashes for the CLI's table output).
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Session file not found: {path}")

    with tempfile.TemporaryDirectory(prefix="aspipe-verify-") as td:
        work = Path(td)
        _extract_archive(path, work)

        manifest_path = work / _MANIFEST_NAME
        if not manifest_path.exists():
            raise ValueError(
                f"archive is missing required {_MANIFEST_NAME!r}"
            )
        manifest_dict = yaml.safe_load(manifest_path.read_text()) or {}
        manifest = Manifest.model_validate(manifest_dict)
        # Build a minimal Session — just the manifest is enough for the CLI's
        # header. Full reconstruction would force re-reading every parquet.
        session = Session(manifest=manifest)

        chain = IntegrityChain.compute(work)
        result = IntegrityChain.verify(work)
        return session, VerifyOutcome(chain=chain, result=result)


from dataclasses import dataclass  # noqa: E402  (small helper after main API)


@dataclass
class VerifyOutcome:
    chain: dict
    result: object  # animalsensepipe.session.integrity.VerifyResult
