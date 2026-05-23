"""Smoke test for the CLI — confirms Typer wiring works."""
from typer.testing import CliRunner

from robustcard_cli.main import app


runner = CliRunner()


def test_version():
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "robustcard" in result.stdout


def test_scan_help():
    result = runner.invoke(app, ["scan", "--help"])
    assert result.exit_code == 0
    assert "--model" in result.stdout
    assert "--budget" in result.stdout
