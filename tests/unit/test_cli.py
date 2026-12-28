"""Tests for the CLI."""

import pytest
from click.testing import CliRunner

from circuit_maintenance_parser.cli import main


@pytest.mark.parametrize("missing_header", ["Subject", "Date"])
def test_cli_reports_unreadable_email(tmp_path, missing_header):
    """An email that can't be loaded exits with an error message instead of a traceback."""
    headers = {"Subject": "Maintenance", "Date": "Tue, 22 Dec 2026 10:00:00 +0000"}
    del headers[missing_header]
    email_file = tmp_path / "notification.eml"
    email_file.write_text("".join(f"{key}: {value}\n" for key, value in headers.items()) + "\nbody\n", encoding="utf-8")

    result = CliRunner().invoke(main, ["--data-file", str(email_file), "--data-type", "email"])

    assert result.exit_code == 1
    assert isinstance(result.exception, SystemExit)
    assert f"Could not load notification data from {email_file}" in result.output
