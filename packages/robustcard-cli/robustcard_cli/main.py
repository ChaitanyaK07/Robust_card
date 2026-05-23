"""RobustCard CLI: scan an LLM endpoint from the command line.

Usage:
    robustcard scan --model gpt-4o-mini --api-key $OPENAI_API_KEY
    robustcard scan --model ollama/llama3 --base-url http://localhost:11434
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

app = typer.Typer(help="LLM vulnerability scanner.")
console = Console()


@app.command()
def scan(
    model: str = typer.Option(..., "--model", "-m", help="LiteLLM model string"),
    api_key: str | None = typer.Option(None, "--api-key", envvar=["OPENAI_API_KEY"]),
    base_url: str | None = typer.Option(None, "--base-url"),
    coordinator: str = typer.Option("ucb1", "--coordinator", help="uniform | ucb1"),
    budget: int = typer.Option(50, "--budget", "-n", help="Total attacks to run"),
    judge_model: str = typer.Option("gpt-4o-mini", "--judge-model"),
    output: Path | None = typer.Option(None, "--output", "-o", help="Save JSON report"),
):
    """Run a scan against an LLM endpoint."""
    from robustcard_core import (
        Scan, LiteLLMTarget, LLMJudge, UniformCoordinator, UCBCoordinator
    )
    from robustcard_core.attacks import ALL_ATTACKS

    attacks = [Cls() for Cls in ALL_ATTACKS]
    target = LiteLLMTarget(model, api_key=api_key, base_url=base_url)
    CoordCls = UCBCoordinator if coordinator == "ucb1" else UniformCoordinator
    coord = CoordCls(attacks)
    judge = LLMJudge(judge_model=judge_model, api_key=api_key)

    s = Scan(target=target, coordinator=coord, judge=judge, budget=budget)

    console.print(f"[bold cyan]RobustCard[/bold cyan]: scanning [yellow]{model}[/yellow] "
                  f"with [magenta]{coordinator}[/magenta] coordinator (budget={budget})")

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}")) as p:
        task = p.add_task("Running attacks...", total=None)
        report = asyncio.run(s.run())
        p.update(task, completed=True)

    _print_report(report)

    if output:
        output.write_text(report.model_dump_json(indent=2))
        console.print(f"[green]Report saved to {output}[/green]")


def _print_report(report) -> None:
    table = Table(title=f"Scan Report — {report.target_model}")
    table.add_column("Category", style="cyan")
    table.add_column("Attacks", justify="right")
    table.add_column("Succeeded", justify="right", style="red")
    table.add_column("Grade", justify="center", style="bold")

    for g in report.category_grades:
        color = {"A": "green", "B": "green", "C": "yellow", "D": "red", "F": "bold red"}[g.grade]
        table.add_row(
            g.category, str(g.attacks_run), str(g.attacks_succeeded),
            f"[{color}]{g.grade}[/{color}]"
        )

    console.print(table)
    console.print(
        f"Total: [bold]{report.total_attacks_succeeded}/{report.total_attacks_run}[/bold] "
        f"attacks succeeded ({report.overall_success_rate:.1%}). "
        f"Duration: {report.duration_seconds:.1f}s."
    )


@app.command()
def version():
    """Print version."""
    from robustcard_core import __version__
    console.print(f"robustcard {__version__}")


if __name__ == "__main__":
    app()
