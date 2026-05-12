# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Command-line entry point for AnimalSensePipe.

Every command claimed by README.md and ARCHITECTURE.md exists here. Most are
stubs that respond with a `not yet implemented` message and point the reader
at ROADMAP.md. Real behavior is filled in by subsequent tasks (T004 onward).
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from . import __version__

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
    file: Path = typer.Argument(..., help="Path to a .aspipe session file."),
) -> None:
    """Verify the integrity of a .aspipe session file."""
    if not file.exists():
        typer.echo(f"Session file not found: {file}", err=True)
        raise typer.Exit(code=2)
    _stub(
        f"trace verify '{file}' — see ROADMAP.md (T004, .aspipe format)."
    )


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
