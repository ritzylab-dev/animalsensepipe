# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""SHA-256 chained integrity for the .aspipe v0 format.

Algorithm: list every file in the archive directory in lexicographic order
(excluding the `INTEGRITY` file itself), compute SHA-256 of each file's
bytes, and chain those per-file hashes into a single chain hash by
SHA-256-hashing their concatenation.

The on-disk `INTEGRITY` text file mirrors the structure of a Unix
``sha256sum`` listing with a leading comment block and a trailing chain
hash. See `docs/spec/aspipe-v0.md` for the full grammar.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


INTEGRITY_FILENAME = "INTEGRITY"
_HEADER = (
    "# AnimalSensePipe .aspipe integrity manifest v0\n"
    "# Format: SHA-256 chain over lexicographically sorted file paths\n"
    "# Schema: aspipe-v0\n"
)
_CHAIN_PREFIX = (
    "# Chain hash (SHA-256 of concatenated per-file hashes "
    "in this listing order):\n"
)


@dataclass
class VerifyFailure:
    path: str
    reason: str


@dataclass
class VerifyResult:
    ok: bool
    summary: str
    failures: list[VerifyFailure] = field(default_factory=list)


def _iter_archive_files(archive_dir: Path) -> Iterable[Path]:
    """Yield every file under archive_dir, excluding INTEGRITY itself."""
    for p in sorted(archive_dir.rglob("*")):
        if not p.is_file():
            continue
        if p.name == INTEGRITY_FILENAME and p.parent == archive_dir:
            continue
        yield p


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(64 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


class IntegrityChain:
    """Compute, format, parse, and verify the .aspipe integrity chain."""

    @staticmethod
    def compute(archive_dir: Path) -> dict:
        """Compute the integrity chain for ``archive_dir``.

        Returns ``{"files": {relpath: sha256}, "chain_hash": sha256}``.
        File order is lexicographic over the archive-relative paths.
        """
        archive_dir = Path(archive_dir)
        files: dict[str, str] = {}
        for p in _iter_archive_files(archive_dir):
            rel = p.relative_to(archive_dir).as_posix()
            files[rel] = _sha256_file(p)
        # Re-sort the dict by key so insertion order is deterministic.
        files = {k: files[k] for k in sorted(files)}
        chain_input = "".join(files[k] for k in files).encode("ascii")
        chain_hash = _sha256_bytes(chain_input)
        return {"files": files, "chain_hash": chain_hash}

    @staticmethod
    def format_integrity_file(chain: dict) -> str:
        """Render the integrity chain to the canonical text format."""
        generated = datetime.now(tz=timezone.utc).isoformat(timespec="seconds")
        lines: list[str] = []
        lines.append(_HEADER.rstrip("\n"))
        lines.append(f"# Generated: {generated}")
        lines.append("")
        for path, sha in chain["files"].items():
            lines.append(f"{sha}  {path}")
        lines.append("")
        lines.append(_CHAIN_PREFIX.rstrip("\n"))
        lines.append(chain["chain_hash"])
        lines.append("")
        return "\n".join(lines)

    @staticmethod
    def verify(archive_dir: Path) -> VerifyResult:
        """Verify ``archive_dir`` against its committed ``INTEGRITY`` file."""
        archive_dir = Path(archive_dir)
        integrity_path = archive_dir / INTEGRITY_FILENAME
        if not integrity_path.exists():
            return VerifyResult(
                ok=False,
                summary="INTEGRITY file missing from archive",
                failures=[VerifyFailure(path=INTEGRITY_FILENAME, reason="missing")],
            )

        committed = parse_integrity_file(integrity_path.read_text())
        actual = IntegrityChain.compute(archive_dir)

        failures: list[VerifyFailure] = []
        committed_files = committed["files"]
        actual_files = actual["files"]

        for path in sorted(set(committed_files) | set(actual_files)):
            if path not in actual_files:
                failures.append(VerifyFailure(path=path, reason="missing"))
            elif path not in committed_files:
                failures.append(VerifyFailure(path=path, reason="unexpected"))
            elif actual_files[path] != committed_files[path]:
                failures.append(VerifyFailure(path=path, reason="hash mismatch"))

        if not failures and actual["chain_hash"] != committed["chain_hash"]:
            failures.append(
                VerifyFailure(path="<chain>", reason="chain hash mismatch")
            )

        if failures:
            return VerifyResult(
                ok=False,
                summary=f"{len(failures)} integrity failure(s)",
                failures=failures,
            )
        return VerifyResult(
            ok=True,
            summary="integrity verified",
            failures=[],
        )


def parse_integrity_file(text: str) -> dict:
    """Parse the canonical INTEGRITY text into ``{files, chain_hash}``.

    Comment lines (``# …``) and blank lines are ignored. Per-file lines
    have the form ``<sha256> <relpath>``. The final non-comment line is
    the chain hash.
    """
    files: dict[str, str] = {}
    chain_hash: str | None = None
    pending_chain = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            if "Chain hash" in line:
                pending_chain = True
            continue
        if pending_chain:
            chain_hash = line
            pending_chain = False
            continue
        # File line: "<sha256>  <path>"
        parts = line.split(maxsplit=1)
        if len(parts) != 2:
            raise ValueError(f"malformed integrity line: {raw!r}")
        sha, path = parts
        files[path] = sha
    if chain_hash is None:
        raise ValueError("integrity file missing chain hash")
    return {"files": files, "chain_hash": chain_hash}


def verify(archive_dir: Path) -> VerifyResult:
    """Module-level alias for :py:meth:`IntegrityChain.verify`."""
    return IntegrityChain.verify(archive_dir)
