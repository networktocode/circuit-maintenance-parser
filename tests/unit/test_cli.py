"""Tests for the `circuit-maintenance-parser` command line interface."""

import json
import logging
import os
import re
from pathlib import Path
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from circuit_maintenance_parser.cli import main

dir_path = os.path.dirname(os.path.realpath(__file__))

ICAL_FILE = str(Path(dir_path, "data", "ical", "ical1"))
ICAL_RESULT_FILE = Path(dir_path, "data", "ical", "ical1_result.json")
ICAL_NO_ACCOUNT_FILE = str(Path(dir_path, "data", "ical", "ical_no_account"))
COGENT_EMAIL_FILE = str(Path(dir_path, "data", "cogent", "cogent4.eml"))
COGENT_RESULT_FILE = Path(dir_path, "data", "cogent", "cogent4_result_combined.json")


@pytest.fixture(name="basic_config", autouse=True)
def fixture_basic_config():
    """Stop the CLI from reconfiguring the root logger for the rest of the test session."""
    with patch("circuit_maintenance_parser.cli.logging.basicConfig") as mock_basic_config:
        yield mock_basic_config


def run_cli(*args):
    """Invoke the CLI in-process and return the click `Result`."""
    return CliRunner().invoke(main, list(args))


def parsed_notifications(output):
    """Extract the JSON notifications printed between the CLI section headers."""
    blocks = re.findall(r"Circuit Maintenance Notification #\d+\n(.*?)\nMetadata #\d+", output, re.DOTALL)
    return [json.loads(block) for block in blocks]


def load_expected(results_file):
    """Load the expected notifications from a result fixture."""
    with open(results_file, encoding="utf-8") as res_file:
        return json.load(res_file)


def test_cli_parses_ical_with_default_provider():
    """With no options beyond `--data-file`, the CLI parses iCal data with the generic provider."""
    result = run_cli("--data-file", ICAL_FILE)

    assert result.exit_code == 0, result.output
    assert parsed_notifications(result.stdout) == load_expected(ICAL_RESULT_FILE)
    assert "Metadata #0" in result.stdout
    assert "provider='genericprovider'" in result.stdout
    assert "Metadata #1" not in result.stdout


def test_cli_parses_email_with_selected_provider():
    """`--provider-type` selects the provider and `--data-type email` reads an `.eml` file."""
    result = run_cli("--provider-type", "cogent", "--data-type", "email", "--data-file", COGENT_EMAIL_FILE)

    assert result.exit_code == 0, result.output
    assert parsed_notifications(result.stdout) == load_expected(COGENT_RESULT_FILE)
    assert "provider='cogent'" in result.stdout


def test_cli_email_data_type_requires_eml_file():
    """`--data-type email` refuses a file that does not end in `.eml`."""
    result = run_cli("--data-type", "email", "--data-file", ICAL_FILE)

    assert result.exit_code == 1
    assert "File format not supported, only *.eml" in result.stderr
    assert "Circuit Maintenance Notification" not in result.stdout


def test_cli_reports_provider_error():
    """A notification the provider cannot process exits 1 with the provider's error."""
    result = run_cli("--data-file", ICAL_NO_ACCOUNT_FILE)

    assert result.exit_code == 1
    assert "Provider processing failed: Failed creating Maintenance notification for GenericProvider." in result.stderr
    assert "account" in result.stderr


def test_cli_reports_unsupported_provider():
    """If no provider class can be built, the CLI names the requested provider type and exits 1."""
    with patch("circuit_maintenance_parser.cli.init_provider", return_value=None) as mock_init_provider:
        result = run_cli("--provider-type", "cogent", "--data-file", ICAL_FILE)

    mock_init_provider.assert_called_once_with("cogent")
    assert result.exit_code == 1
    assert "Provider type cogent is not supported." in result.stderr


@pytest.mark.parametrize(
    "args, message",
    [
        (["--provider-type", "not-a-provider", "--data-file", ICAL_FILE], "Invalid value for '--provider-type'"),
        ([], "Missing option '--data-file'"),
    ],
)
def test_cli_rejects_bad_arguments(args, message):
    """Click validates the provider choice and the required `--data-file` option before parsing."""
    result = run_cli(*args)

    assert result.exit_code == 2
    assert message in result.stderr


@pytest.mark.parametrize(
    "verbosity_args, expected_level",
    [
        ([], logging.WARNING),
        (["-v"], logging.INFO),
        (["-vv"], logging.DEBUG),
        (["--verbose", "--verbose"], logging.DEBUG),
    ],
)
def test_cli_verbosity_sets_log_level(basic_config, verbosity_args, expected_level):
    """Each `-v` lowers the logging threshold by one level from WARNING."""
    result = run_cli(*verbosity_args, "--data-file", ICAL_FILE)

    assert result.exit_code == 0, result.output
    basic_config.assert_called_once_with(level=expected_level)
