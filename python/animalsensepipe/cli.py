# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Command-line entry point for AnimalSensePipe.

Every command claimed by README.md and ARCHITECTURE.md exists here. Most
remain stubs that respond with a `not yet implemented` message and point
the reader at ROADMAP.md. The exception is `trace verify`, wired in T003
to a real implementation that verifies a `.aspipe` archive's SHA-256
integrity chain.
"""

from __future__ import annotations

import tarfile
from pathlib import Path
from typing import Optional

import typer
import zstandard
from pydantic import ValidationError
from rich.console import Console
from rich.table import Table

from . import __version__
from .session.io import verify_integrity_from_archive

app = typer.Typer(
    name="animalsensepipe",
    help="Open sensor pipeline for animal-augmented sensing.",
    add_completion=False,
    no_args_is_help=True,
)

trace_app = typer.Typer(
    help="Inspect and report on .aspipe session files.",
    no_args_is_help=True,
)
app.add_typer(trace_app, name="trace")

_console = Console()


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"animalsensepipe {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="Show the package version and exit.",
    ),
) -> None:
    """AnimalSensePipe command-line interface."""


def _stub(message: str) -> None:
    typer.echo(f"[not yet implemented] {message}")


@app.command()
def init(
    kit: str = typer.Option(
        ...,
        "--kit",
        help="Kit identifier (e.g. 'collar-v0').",
    ),
) -> None:
    """Initialize a deployment from a reference kit."""
    _stub(f"init for kit '{kit}' — see ROADMAP.md (MVP-1, firmware scaffolding).")


@app.command()
def deploy(
    location: str = typer.Option(
        ...,
        "--location",
        help="Deployment location label (e.g. 'home', 'pasture-3').",
    ),
    animal: str = typer.Option(
        ...,
        "--animal",
        help="Animal identifier (e.g. 'max').",
    ),
) -> None:
    """Start a deployment session for one animal at one location."""
    _stub(
        f"deploy at location '{location}' for animal '{animal}' — "
        "see ROADMAP.md (MVP-1, ingestion service)."
    )


@app.command()
def run(
    config: Path = typer.Option(
        ...,
        "--config",
        help="Path to a session config file.",
    ),
) -> None:
    """Run a session from a config file."""
    if not config.exists():
        typer.echo(f"Config file not found: {config}", err=True)
        raise typer.Exit(code=2)
    _stub(f"run with config '{config}' — see ROADMAP.md.")


@trace_app.command("verify")
def trace_verify(
    path: Path = typer.Argument(..., help="Path to a .aspipe session file."),
) -> None:
    """Verify the integrity of a .aspipe session archive."""
    if not path.exists():
        _console.print(f"[red]Session file not found:[/red] {path}")
        raise typer.Exit(code=2)
    try:
        session, outcome = verify_integrity_from_archive(path)
    except (zstandard.ZstdError, tarfile.TarError, ValueError) as e:
        _console.print(f"[red]FAIL[/red] {path}: {e}")
        raise typer.Exit(code=1) from e
    except ValidationError as e:
        _console.print(f"[red]FAIL[/red] {path}: invalid manifest — {e.error_count()} error(s)")
        raise typer.Exit(code=1) from e

    result = outcome.result
    chain = outcome.chain

    table = Table(title=f"Integrity: {session.manifest.session_id}")
    table.add_column("File", overflow="fold")
    table.add_column("SHA-256", overflow="fold", no_wrap=False)
    for rel_path, sha in chain["files"].items():
        table.add_row(rel_path, sha)
    table.add_row("[bold]<chain>[/bold]", chain["chain_hash"])
    _console.print(table)

    if result.ok:
        _console.print("[green]OK[/green] Chain integrity verified.")
        raise typer.Exit(code=0)
    _console.print(f"[red]FAIL[/red] {result.summary}")
    for failure in result.failures:
        _console.print(f"  · {failure.path}: {failure.reason}")
    raise typer.Exit(code=1)


@trace_app.command("report")
def trace_report(
    file: Path = typer.Argument(..., help="Path to a .aspipe session file."),
    compliance: str = typer.Option(
        ...,
        "--compliance",
        help="Compliance scheme to report against (e.g. 'baseline').",
    ),
) -> None:
    """Generate a compliance report for a .aspipe session file."""
    _stub(
        f"trace report '{file}' against scheme '{compliance}' — "
        "see ROADMAP.md (T004, .aspipe format)."
    )


if __name__ == "__main__":
    app()
