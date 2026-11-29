"""CLI entry point for agent-explain.

Usage:
    agent-explain plan.md           # rich table projection (primary)
    agent-explain plan.md --json    # JSON for pre-approval gate

The projection is the app's single command (typer collapses a one-command
app onto the root), so the documented bare invocation works directly. The
v0.6.0 `explain` subcommand prefix was an undocumented workaround for the
missing root argument and has been removed.
"""

from __future__ import annotations

from pathlib import Path

import typer

from . import __version__
from .parser import parse_plan
from .projector import project
from .renderer import render_json, render_table

app = typer.Typer(
    name="agent-explain",
    help=(
        "Dry-run EXPLAIN for coding-agent plans: projects each step's "
        "tokens, tool-calls, risk-class, and files-touched before you "
        "approve."
    ),
    add_completion=False,
    no_args_is_help=True,
)


@app.command()
def explain(
    version: bool = typer.Option(
        False,
        "--version",
        help="Show the installed version and exit.",
        is_eager=True,
    ),
    plan_file: Path = typer.Argument(
        None,
        exists=True,
        dir_okay=False,
        readable=True,
        help="Path to the markdown plan file to project.",
    ),
    json_output: bool = typer.Option(
        False,
        "--json",
        help="Output as JSON for piping into a pre-approval gate.",
    ),
) -> None:
    """Project a coding-agent plan's cost and risk before execution."""
    if version:
        typer.echo(f"agent-explain {__version__}")
        raise typer.Exit()
    if plan_file is None:
        # Optional-argument form of no_args_is_help: a bare `agent-explain`
        # (and `--version` before a plan is given) must never crash on a
        # missing required argument.
        typer.echo(
            "Usage: agent-explain <plan.md> [--json]\n"
            "Try 'agent-explain --help' for more information.",
            err=True,
        )
        raise typer.Exit(1)
    try:
        text = plan_file.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        # A plan saved under a legacy code page (Windows-1252/latin-1) is an
        # input error to report, not a decoder traceback to dump.
        typer.echo(
            f"agent-explain: cannot read {plan_file} as UTF-8 text "
            f"({exc.reason} at byte {exc.start}).",
            err=True,
        )
        raise typer.Exit(2)
    plan = parse_plan(text)
    if not plan.steps:
        # An empty projection must never look like a clean pass: --json is the
        # pre-approval gate contract, so "no steps" is an input error here.
        typer.echo(
            f"agent-explain: no steps parsed from {plan_file} — expected step "
            "headers (## Step 1: ...), a numbered list or blank-line paragraphs.",
            err=True,
        )
        raise typer.Exit(2)
    # Resolve plan-referenced file paths against the plan file's directory, not
    # the CLI's working directory, so the "sampled" confidence basis is stable
    # regardless of where the user invokes the command from.
    proj = project(plan, base_dir=plan_file.parent)

    if json_output:
        render_json(proj)
    else:
        render_table(proj)


def main() -> None:
    """Entry point for the ``agent-explain`` console script."""
    app()


if __name__ == "__main__":
    main()
